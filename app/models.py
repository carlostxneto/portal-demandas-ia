"""Tabelas do banco (ORM). Cada classe vira uma tabela no Postgres."""

from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Demanda(Base):
    __tablename__ = "demandas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    titulo: Mapped[str] = mapped_column(String(200))
    descricao: Mapped[str] = mapped_column(Text)
    solicitante: Mapped[str] = mapped_column(String(120))
    area: Mapped[str | None] = mapped_column(String(120), nullable=True)

    equipamento: Mapped[str | None] = mapped_column(String(30), nullable=True, index=True)

    # Campos preenchidos pela triagem
    prioridade: Mapped[str] = mapped_column(String(20), index=True)
    disciplina: Mapped[str] = mapped_column(String(30), index=True)
    risco_seguranca: Mapped[bool] = mapped_column(Boolean, default=False)
    justificativa: Mapped[str] = mapped_column(Text)
    origem_triagem: Mapped[str] = mapped_column(String(20))  # "llm" ou "regras"

    status: Mapped[str] = mapped_column(String(20), default="aberta")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
