import json
import threading
from pathlib import Path
from typing import Any, Union

_LOCK = threading.Lock()


def read_json(path: Union[str, Path], default=None) -> Any:
    path = Path(path)
    if not path.exists():
        return default if default is not None else []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Union[str, Path], data: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


def append_json(path: Union[str, Path], item: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK:
        current = []
        if path.exists():
            with open(path, encoding="utf-8") as f:
                current = json.load(f)
        current.append(item)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(current, f, ensure_ascii=False, indent=2)


def upsert_by_key(path: Union[str, Path], item: dict, key: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK:
        current = []
        if path.exists():
            with open(path, encoding="utf-8") as f:
                current = json.load(f)
        idx = next((i for i, x in enumerate(current) if x.get(key) == item.get(key)), None)
        if idx is not None:
            current[idx] = item
        else:
            current.append(item)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(current, f, ensure_ascii=False, indent=2)
