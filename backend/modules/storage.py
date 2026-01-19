import json
import os
from datetime import datetime


def _data_dir():
    base = os.path.dirname(os.path.dirname(__file__))
    path = os.path.join(base, "data")
    os.makedirs(path, exist_ok=True)
    return path


def _store_path():
    return os.path.join(_data_dir(), "store.json")


def load_store():
    path = _store_path()
    if not os.path.exists(path):
        return {"snapshots": {}}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_store(store):
    path = _store_path()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False, indent=2)


def today_key():
    return datetime.utcnow().strftime("%Y-%m-%d")
