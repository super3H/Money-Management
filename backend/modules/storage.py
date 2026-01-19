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
        return {"snapshots": {}, "model_configs": {}}
    with open(path, "r", encoding="utf-8") as f:
        store = json.load(f)
        store.setdefault("snapshots", {})
        store.setdefault("model_configs", {})
        return store


def save_store(store):
    path = _store_path()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False, indent=2)


def get_model_config(provider):
    store = load_store()
    return store.get("model_configs", {}).get(provider, {})


def set_model_config(provider, config):
    store = load_store()
    store.setdefault("model_configs", {})
    store["model_configs"][provider] = config
    save_store(store)


def today_key():
    return datetime.utcnow().strftime("%Y-%m-%d")
