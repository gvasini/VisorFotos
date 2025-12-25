# src/core/config.py

import os
import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".visor_fotos"
CONFIG_FILE = CONFIG_DIR / "config.json"
FECHAS_MEM_FILE = CONFIG_DIR / "fechas_mem.json"


def ensure_config_dir():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return default


def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    except:
        pass

