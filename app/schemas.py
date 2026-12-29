"""Contratos de dados (Pydantic): o que entra e o que sai da API e do LLM."""

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Prioridade(StrEnum):
    baixa = "baixa"
    media = "media"
    alta = "alta"
    critica = "critica"


class Disciplina(StrEnum):
    eletrica = "eletrica"
    mecanica = "mecanica"
    automacao = "automacao"
    instrumentacao = "instrumentacao"
    civil = "civil"
    processo = "processo"
    ti_ot = "ti_ot"


class Status(StrEnum):
    aberta = "aberta"
    em_andamento = "em_andamento"
    concluida = "concluida"
    cancelada = "cancelada"


class StatusAtualizar(BaseModel):
    status: Status


class Triagem(BaseModel):
    """Saída estruturada que exigimos do LLM. Se ele fugir do formato, a validação falha."""

    prioridade: Prioridade
    disciplina: Disciplina
    risco_seguranca: bool = Field(description="True se houver risco a pessoas ou ao meio ambiente")
    justificativa: str = Field(description="Uma ou duas frases explicando a classificação")


class DemandaCriar(BaseModel):
    titulo: str = Field(min_length=5, max_length=200)
    descricao: str = Field(min_length=10, max_length=5000)
    solicitante: str = Field(min_length=2, max_length=120)
    area: str | None = Field(default=None, max_length=120, description="Ex.: Britagem, Laminação")
    equipamento: str | None = Field(
        default=None,
        max_length=30,
        pattern=r"^[A-Z0-9]+(-[A-Z0-9]+)*$",
        description="TAG do equipamento. Ex.: TC-05, BB-101A",
    )


class DemandaLer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descricao: str
    solicitante: str
    area: str | None
    equipamento: str | None
    prioridade: Prioridade
    disciplina: Disciplina
    risco_seguranca: bool
    justificativa: str
    origem_triagem: str
    status: str
    criado_em: datetime
