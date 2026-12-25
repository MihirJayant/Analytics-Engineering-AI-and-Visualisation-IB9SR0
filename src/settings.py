# reads config.yaml and starts the log
import logging
from pathlib import Path

import yaml

PROJECT = Path(__file__).resolve().parents[1]


def load_config(path=PROJECT / "config.yaml"):
    path = Path(path).resolve()
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    config["paths"] = {name: path.parent / value for name, value in config["paths"].items()}
    return config


def start_log(file):
    file.parent.mkdir(parents=True, exist_ok=True)
    log = logging.getLogger("pipeline")
    log.setLevel(logging.INFO)
    log.handlers.clear()
    for handler in [logging.StreamHandler(), logging.FileHandler(file, encoding="utf-8")]:
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S"))
        log.addHandler(handler)
    return log
