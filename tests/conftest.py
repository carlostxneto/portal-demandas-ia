"""Configuração compartilhada dos testes.

- Banco: SQLite em memória por padrão; no CI usamos Postgres real via TEST_DATABASE_URL.
- IA: substituída por um classificador falso, então os testes não gastam nada e são determinísticos.
"""

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app, get_classificador
from app.schemas import Disciplina, Prioridade, Triagem


class ClassificadorFalso:
    origem = "falso"

    def classificar(self, titulo: str, descricao: str) -> Triagem:
        return Triagem(
            prioridade=Prioridade.alta,
            disciplina=Disciplina.eletrica,
            risco_seguranca=False,
            justificativa="resposta fixa de teste",
        )


@pytest.fixture
def engine():
    url = os.getenv("TEST_DATABASE_URL", "sqlite://")
    if url.startswith("sqlite"):
        eng = create_engine(url, connect_args={"check_same_thread": False}, poolclass=StaticPool)
    else:
        eng = create_engine(url)
    Base.metadata.drop_all(eng)
    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)


@pytest.fixture
def client(engine):
    TestSession = sessionmaker(bind=engine)

    def db_de_teste():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = db_de_teste
    app.dependency_overrides[get_classificador] = ClassificadorFalso
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
