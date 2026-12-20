"""Feature order frozen against the v4.1 Architecture Explorer."""
import json
from pathlib import Path

NAMES = tuple(json.loads(Path(__file__).with_suffix(".json").read_bytes()))
A, B, C = NAMES[:28], NAMES[28:52], NAMES[52:]
HTML_LIMIT = 2 * 1024 * 1024
