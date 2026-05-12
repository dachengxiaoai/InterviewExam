from src.db.client import DBClient
from src.db.service import DBService
from src.kb.indexer import KBIndexer
from src.kb.retriever import KBRetriever


def test_db_query_department(test_db_path):
    service = DBService(DBClient(str(test_db_path)))
    rows = service.find_employee_department("张三")
    assert rows[0]["department"] == "研发部"


def test_kb_search_annual_leave(kb_path):
    indexer = KBIndexer(str(kb_path))
    indexer.build()
    retriever = KBRetriever(indexer)
    hits = retriever.search("年假怎么计算？")
    assert hits
    assert hits[0]["doc"] == "hr_policies.md"
