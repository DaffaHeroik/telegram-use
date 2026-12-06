"""Dependency-free checks for the default write guard."""
import importlib
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import types

# `writer` imports these modules but does not call their Telegram APIs in this test.
sys.modules.setdefault("reader", types.ModuleType("reader"))
sys.modules.setdefault("agent", types.ModuleType("agent"))
os.environ.pop("TG_ALLOW_SEND", None)
sys.modules.pop("writer", None)
writer = importlib.import_module("writer")

try:
    writer._guard("me")
except RuntimeError as exc:
    assert "TG_ALLOW_SEND=1" in str(exc)
else:
    raise AssertionError("writes should remain disabled unless explicitly enabled")

print("PASS: write guard is disabled by default")
