from src.db.client import DBClient
from src.db.templates import SQL_BY_INTENT


class DBService:
    def __init__(self, client: DBClient):
        self.client = client

    def find_employee_department(self, name: str) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["employee_department"], (name,))

    def find_employee_email(self, name: str) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["employee_email"], (name,))

    def find_employee_manager(self, name: str) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["employee_manager"], (name,))

    def find_department_count(self, department: str) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["department_count"], (department,))

    def find_employee_projects(self, name: str) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["employee_projects"], (name,))

    def find_employee_late_count(self, name: str) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["employee_late_count_2026_02"], (name,))

    def find_employee_late_count_by_month(self, name: str, month_prefix: str) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["employee_late_count_month"], (name, f"{month_prefix}-%"))

    def find_employee_avg_kpi(self, name: str) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["employee_kpi_avg"], (name,))

    def find_employee_project_count(self, name: str) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["employee_project_count"], (name,))

    def find_employee_hire_date(self, name: str) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["employee_hire_date"], (name,))

    def find_department_active_projects(self, department: str) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["department_active_projects"], (department,))

    def find_employee_yearly_performance(self, name: str, year: int) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["employee_yearly_performance"], (name, year))

    def find_active_projects(self) -> list[dict]:
        return self.client.query(SQL_BY_INTENT["active_projects"])
