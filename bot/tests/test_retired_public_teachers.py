from app.former_teachers import mentions_former, public_teacher, public_caption
from app.knowledge.kb import Document, KnowledgeBase

def test_retired_staff_not_public():
    assert public_teacher("Мария Прокудина") == ""
    assert public_teacher("Кальченко Анастасия") == ""
    assert public_teacher("Анастасия Спорыхина") == "Анастасия Спорыхина"
    assert public_caption("My Level 2 — Мария Прокудина") == "My Level 2"
    assert public_caption("My Level 2") == "My Level 2"
    assert mentions_former("с Анастасией Кальченко")

def test_retired_staff_excluded_from_live_and_cms_retrieval():
    kb = KnowledgeBase()
    kb.live_documents = [Document(category="site", title="", text="Педагог Анастасия Кальченко"), Document(category="site",title="",text="Педагог Анастасия Спорыхина")]
    kb._db_docs = lambda: [Document(category="team", title="Прокудина Мария",text="Педагог")]
    docs = kb._all_documents()
    assert all(not mentions_former(d.title + d.text) for d in docs)
    assert any("Спорыхина" in d.text for d in docs)
