import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base,get_db
from app.main import app
@pytest.fixture()
def client():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool);Base.metadata.create_all(engine)
    TestingSession=sessionmaker(bind=engine,autoflush=False,expire_on_commit=False)
    def override():
        db=TestingSession()
        try:yield db
        finally:db.close()
    app.dependency_overrides[get_db]=override
    with TestClient(app) as c:yield c
    app.dependency_overrides.clear();Base.metadata.drop_all(engine);engine.dispose()
@pytest.fixture()
def setup_class(client):
    t=client.post("/api/v1/teachers",json={"teacher_code":"T1","first_name":"Asha","last_name":"Rao","email":"asha@example.com"}).json()
    c=client.post("/api/v1/classes",json={"class_name":"Class 10","section":"A","academic_year":"2026-2027","teacher_id":t["id"]}).json()
    def student(code="S1",email="s1@example.com",class_id=c["id"],section="A"):
        return client.post("/api/v1/students",json={"student_code":code,"first_name":"Riya","last_name":"Shah","email":email,"date_of_birth":"2010-04-02","admission_date":"2024-04-01","class_id":class_id,"section":section})
    return client,t,c,student
