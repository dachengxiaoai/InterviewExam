import os
from pathlib import Path

import yaml


def load_config(skill_root: Path) -> dict:
    cfg_path = skill_root / "config.yaml"
    fallback_path = skill_root / "config.yaml.example"
    file_cfg = {}
    if cfg_path.exists():
        file_cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
    elif fallback_path.exists():
        file_cfg = yaml.safe_load(fallback_path.read_text(encoding="utf-8")) or {}

    db_path = os.getenv("ENTERPRISE_QA_DB_PATH") or file_cfg.get("database", {}).get("path")
    kb_path = os.getenv("ENTERPRISE_QA_KB_PATH") or file_cfg.get("knowledge_base", {}).get("root_path")

    if not db_path or not kb_path:
        raise ValueError("Missing data source config: ENTERPRISE_QA_DB_PATH / ENTERPRISE_QA_KB_PATH")

    db_abs = (skill_root / db_path).resolve() if not Path(db_path).is_absolute() else Path(db_path)
    kb_abs = (skill_root / kb_path).resolve() if not Path(kb_path).is_absolute() else Path(kb_path)
    return {"db_path": str(db_abs), "kb_path": str(kb_abs)}
