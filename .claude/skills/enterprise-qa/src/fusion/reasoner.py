from datetime import date

from src.db.service import DBService


def evaluate_p5_to_p6(name: str, db: DBService) -> dict:
    kpi_rows = db.find_employee_avg_kpi(name)
    proj_rows = db.find_employee_project_count(name)
    hire_rows = db.find_employee_hire_date(name)
    kpi = float(kpi_rows[0]["avg_kpi"]) if kpi_rows and kpi_rows[0]["avg_kpi"] is not None else 0.0
    project_count = int(proj_rows[0]["project_count"]) if proj_rows else 0
    years_of_service = 0.0
    if hire_rows and hire_rows[0].get("hire_date"):
        hire_date = date.fromisoformat(hire_rows[0]["hire_date"])
        current_date = date(2026, 3, 27)
        years_of_service = round((current_date - hire_date).days / 365.0, 2)

    checks = [
        ("入职年限", f"{years_of_service:.2f} 年", years_of_service >= 1),
        ("连续 2 季度 KPI≥85", f"{kpi:.2f}", kpi >= 85),
        ("项目数≥3 个", str(project_count), project_count >= 3),
    ]
    passed = all(item[2] for item in checks)
    return {
        "passed": passed,
        "kpi": kpi,
        "project_count": project_count,
        "years_of_service": years_of_service,
        "checks": checks,
    }
