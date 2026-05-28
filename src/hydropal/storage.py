from __future__ import annotations

import json
from pathlib import Path

from .core import ensure_state


APP_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = APP_ROOT / "data"
STATE_PATH = DATA_DIR / "hydropal_state.json"


def load_state(path: Path = STATE_PATH) -> dict:
    if not path.exists():
        return ensure_state(None)
    with path.open("r", encoding="utf-8") as file:
        return ensure_state(json.load(file))


def save_state(state: dict, path: Path = STATE_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(ensure_state(state), file, indent=2, ensure_ascii=False)


def data_location() -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return STATE_PATH
