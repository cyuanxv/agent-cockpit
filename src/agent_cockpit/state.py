"""Stable state API for integrations that only need state version 1."""

from .workspace import (
    STATE_VERSION,
    add_event,
    atomic_write_json,
    load_state,
    save_state,
    state_schema_error,
    state_base,
    state_path,
)

__all__ = [
    "STATE_VERSION",
    "add_event",
    "atomic_write_json",
    "load_state",
    "save_state",
    "state_schema_error",
    "state_base",
    "state_path",
]
