from src.db.service import DBService
from src.db.templates import SQL_BY_INTENT


class SpyClient:
    def __init__(self):
        self.calls = []

    def query(self, sql, params=()):
        self.calls.append((sql, params))
        return []


def test_sql_templates_use_placeholders_for_user_inputs():
    # 这些模板会接受用户输入，必须包含 ? 占位符，禁止字符串拼接输入。
    requires_params = {
        "employee_department",
        "employee_email",
        "employee_manager",
        "department_count",
        "employee_projects",
        "employee_late_count_2026_02",
        "employee_late_count_month",
        "employee_kpi_avg",
        "employee_project_count",
        "employee_hire_date",
        "department_active_projects",
        "employee_yearly_performance",
    }
    for key in requires_params:
        assert "?" in SQL_BY_INTENT[key], f"{key} must use parameter placeholder"


def test_db_service_always_passes_params_to_client():
    spy = SpyClient()
    service = DBService(spy)  # type: ignore[arg-type]

    service.find_employee_department("张三")
    service.find_employee_email("张三")
    service.find_employee_manager("张三")
    service.find_department_count("研发部")
    service.find_employee_projects("张三")
    service.find_employee_late_count("张三")
    service.find_employee_late_count_by_month("张三", "2026-02")
    service.find_employee_avg_kpi("张三")
    service.find_employee_project_count("张三")
    service.find_employee_hire_date("张三")
    service.find_department_active_projects("研发部")
    service.find_employee_yearly_performance("张三", 2025)
    service.find_active_projects()

    assert len(spy.calls) == 13

    # 前 12 个应带参数
    for i in range(12):
        _, params = spy.calls[i]
        assert isinstance(params, tuple)
        assert len(params) in {1, 2}

    # 最后一个 active_projects 查询不需要用户参数
    _, last_params = spy.calls[-1]
    assert last_params == ()
