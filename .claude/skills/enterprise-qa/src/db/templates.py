SQL_BY_INTENT = {
    "employee_department": "SELECT employee_id, name, department FROM employees WHERE name=? AND status='active'",
    "employee_email": "SELECT employee_id, name, email FROM employees WHERE name=? AND status='active'",
    "employee_manager": """
        SELECT e.employee_id, e.name, m.employee_id as manager_id, m.name as manager_name
        FROM employees e
        LEFT JOIN employees m ON e.manager_id=m.employee_id
        WHERE e.name=? AND e.status='active'
    """,
    "department_count": "SELECT department, COUNT(*) as cnt FROM employees WHERE department=? AND status='active'",
    "employee_projects": """
        SELECT p.project_id, p.name as project_name, pm.role
        FROM project_members pm
        JOIN projects p ON pm.project_id=p.project_id
        JOIN employees e ON pm.employee_id=e.employee_id
        WHERE e.name=?
        ORDER BY p.project_id
    """,
    "employee_late_count_2026_02": """
        SELECT COUNT(*) as late_count
        FROM attendance a
        JOIN employees e ON a.employee_id=e.employee_id
        WHERE e.name=? AND a.status='late' AND a.date LIKE '2026-02-%'
    """,
    "employee_late_count_month": """
        SELECT COUNT(*) as late_count
        FROM attendance a
        JOIN employees e ON a.employee_id=e.employee_id
        WHERE e.name=? AND a.status='late' AND a.date LIKE ?
    """,
    "employee_kpi_avg": """
        SELECT AVG(kpi_score) as avg_kpi
        FROM performance_reviews pr
        JOIN employees e ON pr.employee_id=e.employee_id
        WHERE e.name=?
    """,
    "employee_project_count": """
        SELECT COUNT(*) as project_count
        FROM project_members pm
        JOIN employees e ON pm.employee_id=e.employee_id
        WHERE e.name=?
    """,
    "employee_hire_date": "SELECT hire_date FROM employees WHERE name=? AND status='active'",
    "department_active_projects": """
        SELECT DISTINCT p.project_id, p.name
        FROM projects p
        JOIN project_members pm ON p.project_id=pm.project_id
        JOIN employees e ON pm.employee_id=e.employee_id
        WHERE p.status='active' AND e.department=? AND e.status='active'
        ORDER BY p.project_id
    """,
    "employee_yearly_performance": """
        SELECT quarter, kpi_score, grade
        FROM performance_reviews pr
        JOIN employees e ON pr.employee_id=e.employee_id
        WHERE e.name=? AND pr.year=?
        ORDER BY quarter
    """,
    "active_projects": "SELECT project_id, name FROM projects WHERE status='active' ORDER BY project_id",
}
