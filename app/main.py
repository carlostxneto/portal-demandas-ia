"""API do portal de demandas. Rode com: uvicorn app.main:app --reload"""

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.config import get_settings
from app.database import Base, engine, get_db
from app.schemas import DemandaCriar, DemandaLer, Disciplina, Prioridade, Status, StatusAtualizar
from app.triage import Classificador, criar_classificador


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Versão 1: cria as tabelas na subida. Na semana 3 trocamos por migrações (Alembic).
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Portal de Demandas de Engenharia",
    description="Registra demandas de manutenção e faz a triagem com IA.",
    version="0.1.0",
    lifespan=lifespan,
)


def get_classificador() -> Classificador:
    s = get_settings()
    return criar_classificador(s.anthropic_api_key, s.llm_model)


# Atalhos de injeção de dependência (estilo recomendado pelo FastAPI)
DbSession = Annotated[Session, Depends(get_db)]
ClassificadorDep = Annotated[Classificador, Depends(get_classificador)]


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/demandas", response_model=DemandaLer, status_code=201)
def criar_demanda(
    dados: DemandaCriar,
    db: DbSession,
    classificador: ClassificadorDep,
):
    triagem = classificador.classificar(dados.titulo, dados.descricao)
    demanda = models.Demanda(
        **dados.model_dump(),
        prioridade=triagem.prioridade.value,
        disciplina=triagem.disciplina.value,
        risco_seguranca=triagem.risco_seguranca,
        justificativa=triagem.justificativa,
        origem_triagem=classificador.origem,
    )
    db.add(demanda)
    db.commit()
    db.refresh(demanda)
    return demanda


@app.get("/demandas", response_model=list[DemandaLer])
def listar_demandas(
    db: DbSession,
    prioridade: Prioridade | None = None,
    disciplina: Disciplina | None = None,
    equipamento: str | None = None,
    limite: Annotated[int, Query(ge=1, le=200)] = 50,
):
    consulta = select(models.Demanda).order_by(models.Demanda.id.desc()).limit(limite)
    if prioridade:
        consulta = consulta.where(models.Demanda.prioridade == prioridade.value)
    if disciplina:
        consulta = consulta.where(models.Demanda.disciplina == disciplina.value)
    if equipamento:
        consulta = consulta.where(models.Demanda.equipamento == equipamento)
    return db.scalars(consulta).all()


@app.get("/demandas/{demanda_id}", response_model=DemandaLer)
def obter_demanda(demanda_id: int, db: DbSession):
    demanda = db.get(models.Demanda, demanda_id)
    if demanda is None:
        raise HTTPException(status_code=404, detail="Demanda não encontrada")
    return demanda


# Para onde cada status pode ir. Como um fluxo de ordem de serviço.

TRANSICOES: dict[Status, set[Status]] = {
    Status.aberta: {Status.em_andamento, Status.cancelada},
    Status.em_andamento: {Status.concluida, Status.cancelada},
    Status.cancelada: {Status.aberta},
    Status.concluida: set(),
}


@app.patch("/demandas/{demanda_id}/status", response_model=DemandaLer)
def atualizar_status(demanda_id: int, dados: StatusAtualizar, db: DbSession):
    demanda = db.get(models.Demanda, demanda_id)
    if demanda is None:
        raise HTTPException(status_code=404, detail="Demanda não encontrada")

    atual = Status(demanda.status)
    if dados.status not in TRANSICOES[atual]:
        raise HTTPException(status_code=409, detail=f"Transição inválida: {atual} -> {dados.status}")

    demanda.status = dados.status.value
    db.commit()
    db.refresh(demanda)
    return demanda
