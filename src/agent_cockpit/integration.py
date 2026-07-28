"""Stable integration API; GitHub remains an optional finish strategy."""

from .workspace import (
    finish_direct_main,
    finish_local_only,
    finish_pull_request,
    perform_finish,
    repo_finish_plan,
)

__all__ = [
    "finish_direct_main",
    "finish_local_only",
    "finish_pull_request",
    "perform_finish",
    "repo_finish_plan",
]
