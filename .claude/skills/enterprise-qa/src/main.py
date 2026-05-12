import argparse
import os
from pathlib import Path

from src.config import load_config
from src.orchestrator import EnterpriseQA
from src.response.formatter import render_text


def build_engine() -> EnterpriseQA:
    skill_root = Path(__file__).resolve().parents[1]
    cfg = load_config(skill_root)
    log_path_str = os.getenv("ENTERPRISE_QA_LOG_PATH")
    log_path = Path(log_path_str) if log_path_str else None
    return EnterpriseQA(cfg["db_path"], cfg["kb_path"], log_path=log_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Enterprise QA Skill")
    parser.add_argument("query", type=str, help="user query")
    args = parser.parse_args()
    engine = build_engine()
    print(render_text(engine.answer(args.query)))


if __name__ == "__main__":  # pragma: no cover
    main()
