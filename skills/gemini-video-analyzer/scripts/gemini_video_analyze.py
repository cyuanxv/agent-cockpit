#!/usr/bin/env python3
"""Analyze local videos with Gemini API and produce JSON + Markdown outputs."""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import mimetypes
import os
import re
import shutil
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


API_BASE = "https://generativelanguage.googleapis.com/v1beta"
UPLOAD_BASE = "https://generativelanguage.googleapis.com/upload/v1beta"
CACHE_TTL_HOURS = 24
DEFAULT_GOAL = "内容摘要、分段时间线、关键画面、声音/字幕线索、可剪辑点、二次处理建议和不确定点"
SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".m4v", ".webm"}
CONFIDENCE_VALUES = {"high", "medium", "low"}
INLINE_VIDEO_LIMIT_BYTES = 20 * 1024 * 1024
LIST_FIELDS = [
    "key_moments",
    "visual_observations",
    "audio_observations",
    "text_or_subtitle_observations",
    "editing_suggestions",
    "follow_up_suggestions",
    "uncertainties",
]

TOKEN_RATES = {
    "default_video_per_second": 263,
    "medium_video_per_second": 263,
    "high_video_per_second": 263,
    "low_video_per_second": 66,
    "audio_per_second": 32,
}

# Best-effort estimates. Refresh from Gemini pricing before cost-sensitive runs.
PRICE_TABLE_USD_PER_MILLION = {
    "gemini-2.5-flash": {"input": 0.30, "output": 2.50},
    "gemini-flash-latest": {"input": 0.30, "output": 2.50},
    "gemini-2.5-pro": {"input": 1.25, "output": 10.00},
    "gemini-pro-latest": {"input": 1.25, "output": 10.00},
    "gemini-2.0-flash-lite": {"input": 0.10, "output": 0.40},
    "gemini-2.0-flash-lite-001": {"input": 0.10, "output": 0.40},
    "gemini-flash-lite-latest": {"input": 0.10, "output": 0.40},
}

ROUTE_CANDIDATES = {
    "lite": [
        "gemini-3.1-flash-lite",
        "gemini-3.1-flash-lite-preview",
        "gemini-2.5-flash-lite",
        "gemini-flash-lite-latest",
        "gemini-2.0-flash-lite",
        "gemini-2.0-flash-lite-001",
    ],
    "flash": [
        "gemini-3.5-flash",
        "gemini-3-flash-preview",
        "gemini-2.5-flash",
        "gemini-flash-latest",
        "gemini-2.0-flash",
    ],
    "pro": [
        "gemini-3.1-pro-preview",
        "gemini-2.5-pro",
        "gemini-pro-latest",
        "gemini-3-pro-preview",
        "gemini-3.1-pro-preview",
    ],
}

MEDIA_RESOLUTION_MAP = {
    "default": None,
    "low": "MEDIA_RESOLUTION_LOW",
    "medium": "MEDIA_RESOLUTION_MEDIUM",
    "high": "MEDIA_RESOLUTION_HIGH",
}

REQUIRED_TOP_LEVEL = [
    "video_path",
    "video_basename",
    "run_id",
    "model",
    "duration_seconds",
    "media_resolution",
    "analysis_goal",
    "cost_estimate",
    "one_sentence_conclusion",
    "summary",
    "timeline",
    "key_moments",
    "visual_observations",
    "audio_observations",
    "text_or_subtitle_observations",
    "editing_suggestions",
    "follow_up_suggestions",
    "uncertainties",
]


class GeminiVideoError(RuntimeError):
    pass


def retry_delay(attempt: int) -> float:
    return min(2 ** attempt, 8)


def should_retry_url_error(exc: BaseException) -> bool:
    if isinstance(exc, urllib.error.URLError):
        reason = exc.reason
        return isinstance(reason, (TimeoutError, ssl.SSLError, ConnectionError, OSError))
    return isinstance(exc, (TimeoutError, ssl.SSLError, ConnectionError, OSError))


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def iso_now() -> str:
    return utc_now().replace(microsecond=0).isoformat().replace("+00:00", "Z")


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def cache_dir() -> Path:
    return Path(os.environ.get("GEMINI_VIDEO_CACHE_DIR", "~/.cache/gemini-video-analyzer")).expanduser()


def cache_path() -> Path:
    return cache_dir() / "models.json"


def default_out_root() -> Path:
    return Path(os.environ.get("GEMINI_VIDEO_OUT_DIR", "~/Downloads/gemini-video-analyzer-outputs")).expanduser()


def read_dotenv(path: Path) -> Dict[str, str]:
    values: Dict[str, str] = {}
    if not path.exists():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def gemini_key() -> str:
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key
    search_paths = [Path.cwd() / ".env", repo_root() / ".env"]
    for path in search_paths:
        key = read_dotenv(path).get("GEMINI_API_KEY")
        if key:
            return key
    raise GeminiVideoError("missing GEMINI_API_KEY in environment or workspace root .env")


def sanitize(text: str, key: Optional[str] = None) -> str:
    if key:
        text = text.replace(key, "[REDACTED_GEMINI_API_KEY]")
    return text


def with_key(url: str, key: str) -> str:
    separator = "&" if "?" in url else "?"
    return f"{url}{separator}key={urllib.parse.quote(key)}"


def http_json(
    method: str,
    url: str,
    key: str,
    payload: Optional[Dict[str, Any]] = None,
    headers: Optional[Dict[str, str]] = None,
    timeout: int = 60,
    retries: int = 2,
) -> Dict[str, Any]:
    request_headers = {"Content-Type": "application/json"}
    if headers:
        request_headers.update(headers)
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    last_error: Optional[BaseException] = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(with_key(url, key), data=data, headers=request_headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                body = response.read().decode("utf-8", errors="replace")
            break
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            try:
                detail = json.loads(body)
            except json.JSONDecodeError:
                detail = {"raw": sanitize(body, key)}
            if exc.code in {429, 500, 502, 503, 504} and attempt < retries:
                last_error = exc
                time.sleep(retry_delay(attempt))
                continue
            raise GeminiVideoError(f"HTTP {exc.code} for {url}: {sanitize(json.dumps(detail, ensure_ascii=False), key)}") from exc
        except urllib.error.URLError as exc:
            last_error = exc
            if attempt < retries and should_retry_url_error(exc):
                time.sleep(retry_delay(attempt))
                continue
            raise GeminiVideoError(f"request failed for {url}: {exc}") from exc
    else:
        raise GeminiVideoError(f"request failed for {url}: {last_error}")
    if not body.strip():
        return {}
    try:
        return json.loads(body)
    except json.JSONDecodeError as exc:
        raise GeminiVideoError(f"invalid JSON response from {url}: {sanitize(body[:500], key)}") from exc


def http_raw(
    method: str,
    url: str,
    key: str,
    data: bytes,
    headers: Dict[str, str],
    timeout: int = 600,
    retries: int = 2,
) -> Tuple[Dict[str, str], bytes]:
    last_error: Optional[BaseException] = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(with_key(url, key), data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                response_headers = {k.lower(): v for k, v in response.headers.items()}
                return response_headers, response.read()
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            if exc.code in {429, 500, 502, 503, 504} and attempt < retries:
                last_error = exc
                time.sleep(retry_delay(attempt))
                continue
            raise GeminiVideoError(f"HTTP {exc.code} for {url}: {sanitize(body[:1000], key)}") from exc
        except urllib.error.URLError as exc:
            last_error = exc
            if attempt < retries and should_retry_url_error(exc):
                time.sleep(retry_delay(attempt))
                continue
            raise GeminiVideoError(f"request failed for {url}: {exc}") from exc
    raise GeminiVideoError(f"request failed for {url}: {last_error}")


def normalize_model_name(name: str) -> str:
    return name.split("/", 1)[1] if name.startswith("models/") else name


def full_model_name(name: str) -> str:
    return name if name.startswith("models/") else f"models/{name}"


def load_cache() -> Optional[Dict[str, Any]]:
    path = cache_path()
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def save_cache(cache: Dict[str, Any]) -> None:
    path = cache_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")


def cache_is_fresh(cache: Optional[Dict[str, Any]]) -> bool:
    if not cache:
        return False
    raw = cache.get("last_refreshed_at")
    if not raw:
        return False
    try:
        refreshed = dt.datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return False
    return utc_now() - refreshed < dt.timedelta(hours=int(cache.get("ttl_hours", CACHE_TTL_HOURS)))


def refresh_models(key: str) -> Dict[str, Any]:
    models: List[Dict[str, Any]] = []
    page_token: Optional[str] = None
    while True:
        query = f"{API_BASE}/models?pageSize=1000"
        if page_token:
            query += f"&pageToken={urllib.parse.quote(page_token)}"
        response = http_json("GET", query, key, timeout=30)
        models.extend(response.get("models", []))
        page_token = response.get("nextPageToken")
        if not page_token:
            break
    existing = load_cache() or {}
    cache = {
        "last_refreshed_at": iso_now(),
        "ttl_hours": CACHE_TTL_HOURS,
        "models": models,
        "unavailable_models": existing.get("unavailable_models", {}),
    }
    save_cache(cache)
    return cache


def get_models_cache(key: str, refresh: bool = False) -> Dict[str, Any]:
    cache = load_cache()
    if refresh or not cache_is_fresh(cache):
        return refresh_models(key)
    return cache or refresh_models(key)


def model_map(cache: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    out = {}
    for item in cache.get("models", []):
        name = item.get("name", "")
        if name:
            out[normalize_model_name(name)] = item
    return out


def supports_generate(model: Dict[str, Any]) -> bool:
    return "generateContent" in model.get("supportedGenerationMethods", [])


def mark_model_unavailable(cache: Dict[str, Any], model_name: str, error: str) -> None:
    unavailable = cache.setdefault("unavailable_models", {})
    unavailable[full_model_name(model_name)] = {
        "last_probe_status": "failed",
        "last_probe_error": error[:500],
        "last_probe_at": iso_now(),
    }
    save_cache(cache)


def mark_model_ok(cache: Dict[str, Any], model_name: str) -> None:
    unavailable = cache.setdefault("unavailable_models", {})
    unavailable.pop(full_model_name(model_name), None)
    for item in cache.get("models", []):
        if normalize_model_name(item.get("name", "")) == normalize_model_name(model_name):
            item["last_probe_status"] = "ok"
            item["last_probe_at"] = iso_now()
            item["last_probe_error"] = None
            break
    save_cache(cache)


def probe_model(key: str, cache: Dict[str, Any], model_name: str) -> bool:
    payload = {
        "contents": [{"parts": [{"text": "Reply with exactly: ok"}]}],
        "generationConfig": {"maxOutputTokens": 8, "temperature": 0},
    }
    try:
        response = http_json("POST", f"{API_BASE}/models/{normalize_model_name(model_name)}:generateContent", key, payload, timeout=30)
        text = extract_text(response).strip().lower()
        if "ok" not in text:
            raise GeminiVideoError(f"unexpected probe response: {text[:80]}")
    except GeminiVideoError as exc:
        mark_model_unavailable(cache, model_name, str(exc))
        return False
    mark_model_ok(cache, model_name)
    return True


def available_model_names(cache: Dict[str, Any]) -> List[str]:
    unavailable = set(cache.get("unavailable_models", {}).keys())
    names = []
    for model in cache.get("models", []):
        name = model.get("name", "")
        if not name or "gemini" not in name:
            continue
        if not supports_generate(model):
            continue
        if name in unavailable:
            continue
        names.append(normalize_model_name(name))
    return names


def route_bucket(goal: str) -> str:
    lower = goal.lower()
    if any(word in lower for word in ["批量", "粗", "筛", "screen", "cheap", "快速"]):
        return "lite"
    if any(word in lower for word in ["复杂", "长视频", "产品", "ui", "高风险", "精细", "判断"]):
        return "pro"
    return "flash"


def choose_model(key: str, cache: Dict[str, Any], goal: str, requested: Optional[str] = None, probe: bool = True) -> str:
    model_lookup = model_map(cache)
    if requested:
        normalized = normalize_model_name(requested)
        model = model_lookup.get(normalized)
        if not model:
            raise GeminiVideoError(f"model not found in current Gemini model list: {requested}")
        if not supports_generate(model):
            raise GeminiVideoError(f"model does not support generateContent: {requested}")
        if probe and not probe_model(key, cache, normalized):
            raise GeminiVideoError(f"model probe failed: {requested}")
        return normalized

    buckets = [route_bucket(goal)]
    if buckets[0] == "lite":
        buckets += ["flash", "pro"]
    elif buckets[0] == "pro":
        buckets += ["flash"]
    else:
        buckets += ["lite", "pro"]

    available = set(available_model_names(cache))
    for bucket in buckets:
        for candidate in ROUTE_CANDIDATES[bucket]:
            if candidate in available and (not probe or probe_model(key, cache, candidate)):
                return candidate
        for name in sorted(available):
            if bucket in name and (not probe or probe_model(key, cache, name)):
                return name
    raise GeminiVideoError("no usable Gemini model found")


def ffprobe_duration(video_path: Path) -> Optional[float]:
    if not shutil.which("ffprobe"):
        return None
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(video_path),
    ]
    try:
        output = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip()
        return float(output)
    except (subprocess.CalledProcessError, ValueError):
        return None


def mp4_mvhd_duration(video_path: Path) -> Optional[float]:
    if video_path.suffix.lower() not in {".mp4", ".m4v", ".mov"}:
        return None

    containers = {b"moov", b"trak", b"mdia", b"minf", b"stbl", b"edts"}

    def read_atom_header(handle: Any, end: int) -> Optional[Tuple[bytes, int, int]]:
        start = handle.tell()
        if start + 8 > end:
            return None
        header = handle.read(8)
        if len(header) < 8:
            return None
        size = int.from_bytes(header[:4], "big")
        atom_type = header[4:8]
        header_size = 8
        if size == 1:
            large = handle.read(8)
            if len(large) < 8:
                return None
            size = int.from_bytes(large, "big")
            header_size = 16
        elif size == 0:
            size = end - start
        if size < header_size:
            return None
        return atom_type, start + size, header_size

    def scan(handle: Any, end: int) -> Optional[float]:
        while handle.tell() < end:
            start = handle.tell()
            atom = read_atom_header(handle, end)
            if not atom:
                return None
            atom_type, atom_end, _ = atom
            if atom_end > end:
                return None
            if atom_type == b"mvhd":
                payload = handle.read(min(40, atom_end - handle.tell()))
                if len(payload) < 24:
                    return None
                version = payload[0]
                if version == 0 and len(payload) >= 20:
                    timescale = int.from_bytes(payload[12:16], "big")
                    duration = int.from_bytes(payload[16:20], "big")
                elif version == 1 and len(payload) >= 32:
                    timescale = int.from_bytes(payload[20:24], "big")
                    duration = int.from_bytes(payload[24:32], "big")
                else:
                    return None
                if timescale:
                    return duration / timescale
                return None
            if atom_type in containers:
                found = scan(handle, atom_end)
                if found is not None:
                    return found
            handle.seek(atom_end)
            if handle.tell() <= start:
                return None
        return None

    try:
        with video_path.open("rb") as handle:
            return scan(handle, video_path.stat().st_size)
    except OSError:
        return None


def media_duration(video_path: Path) -> Tuple[Optional[float], str]:
    duration = ffprobe_duration(video_path)
    if duration is not None:
        return duration, "ffprobe"
    duration = mp4_mvhd_duration(video_path)
    if duration is not None:
        return duration, "mp4_mvhd"
    return None, "unknown"


def validate_video_path(path_str: str) -> Path:
    path = Path(path_str).expanduser()
    if not path.exists() or not path.is_file():
        raise GeminiVideoError(f"video not found: {path}")
    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise GeminiVideoError(f"unsupported video extension {path.suffix}; expected one of {sorted(SUPPORTED_EXTENSIONS)}")
    return path


def mime_type_for(path: Path) -> str:
    guessed, _ = mimetypes.guess_type(str(path))
    if guessed:
        return guessed
    return {
        ".mp4": "video/mp4",
        ".mov": "video/quicktime",
        ".m4v": "video/x-m4v",
        ".webm": "video/webm",
    }.get(path.suffix.lower(), "application/octet-stream")


def estimate_cost(video_path: Path, model: str, media_resolution: str = "default") -> Dict[str, Any]:
    duration, duration_source = media_duration(video_path)
    duration_seconds = duration if duration is not None else 0.0
    resolution_key = f"{media_resolution}_video_per_second"
    video_rate = TOKEN_RATES.get(resolution_key, TOKEN_RATES["default_video_per_second"])
    video_tokens = int(round(video_rate * duration_seconds))
    audio_tokens = int(round(TOKEN_RATES["audio_per_second"] * duration_seconds))
    input_total = video_tokens + audio_tokens
    prices = PRICE_TABLE_USD_PER_MILLION.get(normalize_model_name(model))
    input_cost = None
    output_low = None
    output_high = None
    if prices:
        input_cost = round(input_total / 1_000_000 * prices["input"], 6)
        output_low = round(1000 / 1_000_000 * prices["output"], 6)
        output_high = round(5000 / 1_000_000 * prices["output"], 6)
    return {
        "video_path": str(video_path),
        "video_basename": video_path.name,
        "duration_seconds": duration_seconds,
        "duration_source": duration_source,
        "media_resolution": media_resolution,
        "estimated_video_tokens": video_tokens,
        "estimated_audio_tokens": audio_tokens,
        "estimated_input_tokens_total": input_total,
        "model": normalize_model_name(model),
        "estimated_input_cost_usd": input_cost,
        "estimated_output_cost_range_usd": {"low": output_low, "high": output_high},
        "pricing_note": "Best-effort estimate; refresh Gemini pricing before cost-sensitive runs.",
    }


def safe_name(name: str) -> str:
    base = re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-")
    return base[:80] or "video"


def make_run_dir(video_path: Path, out_dir: Optional[str]) -> Path:
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    root = Path(out_dir).expanduser() if out_dir else default_out_root()
    run_dir = root / f"{stamp}-{safe_name(video_path.stem)}"
    run_dir.mkdir(parents=True, exist_ok=False)
    return run_dir


def write_json(path: Path, obj: Any) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def upload_file(key: str, video_path: Path, mime_type: str, run_dir: Path) -> Dict[str, Any]:
    size = video_path.stat().st_size
    start_payload = {"file": {"display_name": video_path.name}}
    headers = {
        "X-Goog-Upload-Protocol": "resumable",
        "X-Goog-Upload-Command": "start",
        "X-Goog-Upload-Header-Content-Length": str(size),
        "X-Goog-Upload-Header-Content-Type": mime_type,
        "Content-Type": "application/json",
    }
    response_headers, _ = http_raw(
        "POST",
        f"{UPLOAD_BASE}/files",
        key,
        json.dumps(start_payload).encode("utf-8"),
        headers,
        timeout=60,
    )
    upload_url = response_headers.get("x-goog-upload-url")
    if not upload_url:
        raise GeminiVideoError("Gemini upload start did not return x-goog-upload-url")
    with video_path.open("rb") as handle:
        data = handle.read()
    upload_headers = {
        "Content-Length": str(size),
        "X-Goog-Upload-Offset": "0",
        "X-Goog-Upload-Command": "upload, finalize",
    }
    last_error: Optional[BaseException] = None
    for attempt in range(3):
        req = urllib.request.Request(upload_url, data=data, headers=upload_headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=900) as response:
                body = response.read().decode("utf-8", errors="replace")
            break
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            if exc.code in {429, 500, 502, 503, 504} and attempt < 2:
                last_error = exc
                time.sleep(retry_delay(attempt))
                continue
            raise GeminiVideoError(f"upload failed HTTP {exc.code}: {sanitize(body[:1000], key)}") from exc
        except urllib.error.URLError as exc:
            last_error = exc
            if attempt < 2 and should_retry_url_error(exc):
                time.sleep(retry_delay(attempt))
                continue
            raise GeminiVideoError(f"upload failed for {upload_url}: {exc}") from exc
    else:
        raise GeminiVideoError(f"upload failed for {upload_url}: {last_error}")
    try:
        result = json.loads(body)
    except json.JSONDecodeError as exc:
        raise GeminiVideoError(f"upload returned invalid JSON: {body[:500]}") from exc
    write_json(run_dir / "file-api-response.json", result)
    return result.get("file", result)


def get_file(key: str, file_name: str) -> Dict[str, Any]:
    return http_json("GET", f"{API_BASE}/{file_name}", key, timeout=60).get("file", {})


def wait_for_file_active(key: str, uploaded_file: Dict[str, Any], run_dir: Path, timeout_seconds: int = 600) -> Dict[str, Any]:
    name = uploaded_file.get("name")
    if not name:
        raise GeminiVideoError("uploaded file missing name")
    deadline = time.time() + timeout_seconds
    current = uploaded_file
    while time.time() < deadline:
        state = current.get("state")
        if state == "ACTIVE":
            write_json(run_dir / "file-api-active.json", current)
            return current
        if state == "FAILED":
            raise GeminiVideoError(f"Gemini file processing failed: {json.dumps(current.get('error', {}), ensure_ascii=False)}")
        time.sleep(5)
        current = get_file(key, name)
    raise GeminiVideoError(f"Gemini file did not become ACTIVE within {timeout_seconds} seconds")


def delete_file(key: str, file_name: str) -> None:
    try:
        http_json("DELETE", f"{API_BASE}/{file_name}", key, timeout=60)
    except GeminiVideoError:
        pass


def output_schema_for_prompt() -> Dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "one_sentence_conclusion": {"type": "string"},
            "summary": {"type": "string"},
            "timeline": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "start_time": {"type": "string"},
                        "end_time": {"type": "string"},
                        "observed_fact": {"type": "string"},
                        "evidence": {"type": "string"},
                        "confidence": {"type": "string"},
                        "review_note": {"type": "string"},
                    },
                    "required": ["start_time", "end_time", "observed_fact", "evidence", "confidence", "review_note"],
                },
            },
            "key_moments": {"type": "array"},
            "visual_observations": {"type": "array", "items": {"type": "string"}},
            "audio_observations": {"type": "array", "items": {"type": "string"}},
            "text_or_subtitle_observations": {"type": "array", "items": {"type": "string"}},
            "editing_suggestions": {"type": "array", "items": {"type": "string"}},
            "follow_up_suggestions": {"type": "array", "items": {"type": "string"}},
            "uncertainties": {"type": "array"},
        },
        "required": [
            "one_sentence_conclusion",
            "summary",
            "timeline",
            "key_moments",
            "visual_observations",
            "audio_observations",
            "text_or_subtitle_observations",
            "editing_suggestions",
            "follow_up_suggestions",
            "uncertainties",
        ],
    }


def build_prompt(goal: str, video_path: Path, estimate: Dict[str, Any]) -> str:
    return f"""请分析这个本地视频文件，目标是：{goal}

视频文件名：{video_path.name}
估算时长：{estimate.get("duration_seconds")} 秒

请只输出合法 JSON，不要 Markdown 代码块，不要解释。

JSON 字段必须包括：
- one_sentence_conclusion
- summary
- timeline
- key_moments
- visual_observations
- audio_observations
- text_or_subtitle_observations
- editing_suggestions
- follow_up_suggestions
- uncertainties

timeline 每条必须包含：
- start_time：MM:SS 或 HH:MM:SS
- end_time：MM:SS 或 HH:MM:SS
- observed_fact：只写视频中能观察或听到的事实
- evidence：说明画面、声音、字幕、旁白、UI 或动作证据
- confidence：只能是 high、medium、low
- review_note：人工回看时应该检查什么

要求：
- 所有正文使用中文。
- 区分观察事实和推测；推测、猜测、低置信内容放入 uncertainties 或 review_note。
- 不要假装看清看不清的内容。
- 尽量给出可复查的时间段，而不是泛泛总结。
"""


def extract_text(response: Dict[str, Any]) -> str:
    parts = response.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    texts = [part.get("text", "") for part in parts if isinstance(part, dict)]
    return "\n".join(texts)


def generate_content(
    key: str,
    model: str,
    prompt: str,
    file_uri: Optional[str] = None,
    mime_type: Optional[str] = None,
    inline_bytes: Optional[bytes] = None,
    media_resolution: str = "default",
    max_output_tokens: int = 8192,
) -> Dict[str, Any]:
    parts: List[Dict[str, Any]] = []
    if file_uri and mime_type:
        parts.append({"file_data": {"mime_type": mime_type, "file_uri": file_uri}})
    if inline_bytes and mime_type:
        parts.append(
            {
                "inline_data": {
                    "mime_type": mime_type,
                    "data": base64.b64encode(inline_bytes).decode("ascii"),
                }
            }
        )
    parts.append({"text": prompt})
    generation_config: Dict[str, Any] = {
        "temperature": 0.2,
        "maxOutputTokens": max_output_tokens,
        "responseMimeType": "application/json",
    }
    media_value = MEDIA_RESOLUTION_MAP.get(media_resolution)
    if media_value:
        generation_config["mediaResolution"] = media_value
    payload = {
        "contents": [{"parts": parts}],
        "generationConfig": generation_config,
    }
    return http_json("POST", f"{API_BASE}/models/{normalize_model_name(model)}:generateContent", key, payload, timeout=900)


def parse_model_json(text: str) -> Dict[str, Any]:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped)
        stripped = re.sub(r"\s*```$", "", stripped)
    first = stripped.find("{")
    last = stripped.rfind("}")
    if first >= 0 and last > first:
        stripped = stripped[first : last + 1]
    return json.loads(stripped)


def repair_json(key: str, model: str, raw_text: str, error: str) -> Dict[str, Any]:
    prompt = f"""下面是一段模型输出，但不是合法 JSON 或不符合要求。请只输出修复后的合法 JSON，不要 Markdown。

错误：
{error}

原始输出：
{raw_text}
"""
    response = generate_content(key, model, prompt, max_output_tokens=8192)
    return parse_model_json(extract_text(response))


def stamp_analysis(
    parsed: Dict[str, Any],
    video_path: Path,
    run_id: str,
    model: str,
    media_resolution: str,
    goal: str,
    estimate: Dict[str, Any],
) -> Dict[str, Any]:
    parsed.setdefault("one_sentence_conclusion", "")
    parsed.setdefault("summary", "")
    parsed.setdefault("timeline", [])
    for field in LIST_FIELDS:
        value = parsed.setdefault(field, [])
        if isinstance(value, str):
            parsed[field] = [value]
        elif value is None:
            parsed[field] = []
        elif not isinstance(value, list):
            parsed[field] = [value]
    parsed.update(
        {
            "video_path": str(video_path),
            "video_basename": video_path.name,
            "run_id": run_id,
            "model": normalize_model_name(model),
            "duration_seconds": estimate.get("duration_seconds", 0),
            "media_resolution": media_resolution,
            "analysis_goal": goal,
            "cost_estimate": estimate,
        }
    )
    return parsed


def validate_analysis(analysis: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    for field in REQUIRED_TOP_LEVEL:
        if field not in analysis:
            errors.append(f"missing top-level field: {field}")
    timeline = analysis.get("timeline")
    if not isinstance(timeline, list):
        errors.append("timeline must be a list")
        return errors
    if not timeline:
        errors.append("timeline must contain at least one entry")
    for idx, entry in enumerate(timeline):
        if not isinstance(entry, dict):
            errors.append(f"timeline[{idx}] must be an object")
            continue
        for field in ["start_time", "end_time", "observed_fact", "evidence", "confidence", "review_note"]:
            if not entry.get(field):
                errors.append(f"timeline[{idx}] missing {field}")
        confidence = str(entry.get("confidence", "")).lower()
        if confidence and confidence not in CONFIDENCE_VALUES:
            errors.append(f"timeline[{idx}] confidence must be high|medium|low")
        for field in ["start_time", "end_time"]:
            value = str(entry.get(field, ""))
            if value and not re.match(r"^\d{1,2}:\d{2}(?::\d{2})?$", value):
                errors.append(f"timeline[{idx}] {field} should be MM:SS or HH:MM:SS")
    for field in LIST_FIELDS:
        if not isinstance(analysis.get(field), list):
            errors.append(f"{field} must be a list")
    return errors


def render_markdown(analysis: Dict[str, Any]) -> str:
    def bullet(items: Any) -> str:
        if isinstance(items, str):
            items = [items]
        elif items is None:
            items = []
        rows = []
        for item in items or []:
            if isinstance(item, dict):
                text = "；".join(f"{k}: {v}" for k, v in item.items())
            else:
                text = str(item)
            rows.append(f"- {text}")
        return "\n".join(rows) if rows else "- 无"

    lines = [
        f"# {analysis.get('video_basename', 'video')} - Gemini Video Analysis",
        "",
        "## 一句话结论",
        "",
        str(analysis.get("one_sentence_conclusion", "")),
        "",
        "## 内容摘要",
        "",
        str(analysis.get("summary", "")),
        "",
        "## 时间线",
        "",
        "| 时间段 | 观察事实 | 证据 | 置信度 | 回看提示 |",
        "|---|---|---|---|---|",
    ]
    for entry in analysis.get("timeline", []):
        if not isinstance(entry, dict):
            continue
        period = f"{entry.get('start_time', '')}-{entry.get('end_time', '')}"
        row = [
            period,
            str(entry.get("observed_fact", "")).replace("|", "/"),
            str(entry.get("evidence", "")).replace("|", "/"),
            str(entry.get("confidence", "")).replace("|", "/"),
            str(entry.get("review_note", "")).replace("|", "/"),
        ]
        lines.append("| " + " | ".join(row) + " |")
    lines += [
        "",
        "## 关键片段",
        "",
        bullet(analysis.get("key_moments", [])),
        "",
        "## 视觉 / 音频 / 字幕线索",
        "",
        "### 视觉",
        "",
        bullet(analysis.get("visual_observations", [])),
        "",
        "### 音频",
        "",
        bullet(analysis.get("audio_observations", [])),
        "",
        "### 字幕 / 文字 / UI",
        "",
        bullet(analysis.get("text_or_subtitle_observations", [])),
        "",
        "## 剪辑或二次处理建议",
        "",
        bullet(analysis.get("editing_suggestions", [])),
        "",
        "## 后续建议",
        "",
        bullet(analysis.get("follow_up_suggestions", [])),
        "",
        "## 不确定点与复查方式",
        "",
        bullet(analysis.get("uncertainties", [])),
        "",
        "## 运行信息",
        "",
        f"- source: `{analysis.get('video_path', '')}`",
        f"- model: `{analysis.get('model', '')}`",
        f"- run_id: `{analysis.get('run_id', '')}`",
        f"- media_resolution: `{analysis.get('media_resolution', '')}`",
    ]
    return "\n".join(lines) + "\n"


def command_models(args: argparse.Namespace) -> int:
    key = gemini_key()
    cache = get_models_cache(key, refresh=args.refresh)
    if args.probe:
        names = available_model_names(cache)
        for bucket in ["lite", "flash", "pro"]:
            for candidate in ROUTE_CANDIDATES[bucket]:
                if candidate in names:
                    status = "ok" if probe_model(key, cache, candidate) else "failed"
                    print(f"{candidate}\t{status}")
                    break
        cache = load_cache() or cache
    names = available_model_names(cache)
    print(f"cache={cache_path()}")
    print(f"last_refreshed_at={cache.get('last_refreshed_at')}")
    print("available_generate_models=")
    for name in names:
        print(f"- {name}")
    return 0


def command_estimate(args: argparse.Namespace) -> int:
    key = gemini_key()
    cache = get_models_cache(key, refresh=False)
    model = choose_model(key, cache, args.goal or DEFAULT_GOAL, args.model, probe=False)
    video_path = validate_video_path(args.video_path)
    estimate = estimate_cost(video_path, model, args.media_resolution)
    print(json.dumps(estimate, ensure_ascii=False, indent=2))
    return 0


def command_validate(args: argparse.Namespace) -> int:
    path = Path(args.target).expanduser()
    analysis_path = path / "analysis.json" if path.is_dir() else path
    analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
    errors = validate_analysis(analysis)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"validation passed: {analysis_path}")
    return 0


def command_render(args: argparse.Namespace) -> int:
    analysis_path = Path(args.analysis_json).expanduser()
    analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
    markdown = render_markdown(analysis)
    out = Path(args.output).expanduser() if args.output else analysis_path.with_name("report.md")
    out.write_text(markdown, encoding="utf-8")
    print(out)
    return 0


def command_analyze(args: argparse.Namespace) -> int:
    key = gemini_key()
    goal = args.goal or DEFAULT_GOAL
    cache = get_models_cache(key, refresh=False)
    model = choose_model(key, cache, goal, args.model, probe=not args.skip_probe)
    video_path = validate_video_path(args.video_path)
    estimate = estimate_cost(video_path, model, args.media_resolution)
    print(json.dumps(estimate, ensure_ascii=False, indent=2))
    if not args.yes:
        answer = input("Upload this video to Gemini API and analyze it? Type yes to continue: ").strip().lower()
        if answer not in {"yes", "y"}:
            print("cancelled")
            return 2
    run_dir = make_run_dir(video_path, args.out_dir)
    run_id = run_dir.name
    mime_type = mime_type_for(video_path)
    prompt = build_prompt(goal, video_path, estimate)
    transport = args.transport
    if transport == "auto":
        transport = "inline" if video_path.stat().st_size <= INLINE_VIDEO_LIMIT_BYTES else "files"
    (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
    write_json(run_dir / "cost-estimate.json", estimate)
    write_json(run_dir / "models-cache-snapshot.json", cache)
    write_json(
        run_dir / "metadata.json",
        {
            "run_id": run_id,
            "created_at": iso_now(),
            "video_path": str(video_path),
            "mime_type": mime_type,
            "model": model,
            "goal": goal,
            "transport": transport,
        },
    )
    uploaded_file: Optional[Dict[str, Any]] = None
    try:
        if transport == "inline":
            inline_size = video_path.stat().st_size
            if inline_size > INLINE_VIDEO_LIMIT_BYTES:
                raise GeminiVideoError(
                    f"inline transport only supports files up to {INLINE_VIDEO_LIMIT_BYTES} bytes; use --transport files"
                )
            response = generate_content(
                key,
                model,
                prompt,
                inline_bytes=video_path.read_bytes(),
                mime_type=mime_type,
                media_resolution=args.media_resolution,
            )
        else:
            uploaded_file = upload_file(key, video_path, mime_type, run_dir)
            active_file = wait_for_file_active(key, uploaded_file, run_dir)
            file_uri = active_file.get("uri")
            if not file_uri:
                raise GeminiVideoError("active uploaded file missing uri")
            response = generate_content(
                key,
                model,
                prompt,
                file_uri=file_uri,
                mime_type=active_file.get("mimeType", mime_type),
                media_resolution=args.media_resolution,
            )
        write_json(run_dir / "raw-response.json", response)
        raw_text = extract_text(response)
        (run_dir / "raw-text.txt").write_text(raw_text, encoding="utf-8")
        try:
            parsed = parse_model_json(raw_text)
        except Exception as exc:
            parsed = repair_json(key, model, raw_text, str(exc))
        analysis = stamp_analysis(parsed, video_path, run_id, model, args.media_resolution, goal, estimate)
        errors = validate_analysis(analysis)
        if errors:
            raise GeminiVideoError("analysis validation failed: " + "; ".join(errors))
        write_json(run_dir / "analysis.json", analysis)
        (run_dir / "report.md").write_text(render_markdown(analysis), encoding="utf-8")
        (run_dir / "run.log").write_text(f"completed_at={iso_now()}\n", encoding="utf-8")
        print(run_dir)
        return 0
    finally:
        if uploaded_file and not args.keep_uploaded:
            name = uploaded_file.get("name")
            if name:
                delete_file(key, name)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analyze local videos with Gemini API.")
    sub = parser.add_subparsers(dest="command", required=True)

    models = sub.add_parser("models", help="List cached/available Gemini models.")
    models.add_argument("--refresh", action="store_true", help="Force refresh the models cache.")
    models.add_argument("--probe", action="store_true", help="Probe representative candidate models.")
    models.set_defaults(func=command_models)

    estimate = sub.add_parser("estimate", help="Estimate video token/cost before upload.")
    estimate.add_argument("video_path")
    estimate.add_argument("--goal", default=DEFAULT_GOAL)
    estimate.add_argument("--model")
    estimate.add_argument("--media-resolution", choices=sorted(MEDIA_RESOLUTION_MAP), default="default")
    estimate.set_defaults(func=command_estimate)

    analyze = sub.add_parser("analyze", help="Upload and analyze a local video.")
    analyze.add_argument("video_path")
    analyze.add_argument("--goal", default=DEFAULT_GOAL)
    analyze.add_argument("--model")
    analyze.add_argument("--media-resolution", choices=sorted(MEDIA_RESOLUTION_MAP), default="default")
    analyze.add_argument("--out-dir")
    analyze.add_argument("--yes", action="store_true", help="Skip interactive upload confirmation.")
    analyze.add_argument("--auto-confirm", action="store_true", dest="yes", help=argparse.SUPPRESS)
    analyze.add_argument("--keep-uploaded", action="store_true", help="Do not delete the Gemini File API object after analysis.")
    analyze.add_argument("--skip-probe", action="store_true", help="Skip the preflight text probe for the selected model.")
    analyze.add_argument(
        "--transport",
        choices=["auto", "files", "inline"],
        default="auto",
        help="Video transfer method. auto uses inline for <=20MB and Files API for larger videos.",
    )
    analyze.set_defaults(func=command_analyze)

    validate = sub.add_parser("validate", help="Validate a run directory or analysis.json.")
    validate.add_argument("target")
    validate.set_defaults(func=command_validate)

    render = sub.add_parser("render", help="Render report.md from analysis.json.")
    render.add_argument("analysis_json")
    render.add_argument("--output")
    render.set_defaults(func=command_render)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except GeminiVideoError as exc:
        try:
            key = gemini_key()
        except GeminiVideoError:
            key = None
        print(f"ERROR: {sanitize(str(exc), key)}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
