"""Triagem de demandas: um LLM com saída estruturada e um plano B por regras.

Ideia central para o portfólio: a IA é uma peça trocável. A API depende apenas
da interface `Classificador`. Nos testes usamos regras ou um falso, sem custo.
"""

import logging
import unicodedata
from typing import Protocol

import anthropic

from app.schemas import Disciplina, Prioridade, Triagem

log = logging.getLogger(__name__)


class Classificador(Protocol):
    origem: str

    def classificar(self, titulo: str, descricao: str) -> Triagem: ...


def _normalizar(texto: str) -> str:
    """Minúsculas e sem acentos, para comparar palavras-chave com segurança."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sem_acento.lower()


# --- Plano B: regras simples (também serve de "baseline" para comparar com o LLM) ---

PALAVRAS_DISCIPLINA: dict[Disciplina, list[str]] = {
    Disciplina.eletrica: [
        "transformadores",
        "gestao de energia",
        "reles de protecao",
        "motor eletrico",
        "disjuntor",
        "painel",
        "subestacao",
        "cabo",
        "tensao",
        "curto",
    ],
    Disciplina.automacao: ["clp", "plc", "scada", "supervisorio", "intertravamento", "logica"],
    Disciplina.instrumentacao: [
        "sensor de temperatura",
        "transmissor de vazao",
        "medidor de umidade",
        "calibracao",
        "valvula de controle",
        "atuadores",
    ],
    Disciplina.mecanica: [
        "rolamento",
        "redutor",
        "correia",
        "vibracao",
        "bomba",
        "mancal",
        "vazamento de oleo",
        "moinhos",
        "britadores",
        "correia transportadora",
        "alimentador vibratorio",
    ],
    Disciplina.civil: ["estrutura", "concreto", "fundacao", "telhado", "piso"],
    Disciplina.processo: ["rendimento", "producao", "receita", "dosagem", "qualidade do produto"],
    Disciplina.ti_ot: ["rede", "servidor", "pims", "historiador", "firewall", "switch"],
}

PALAVRAS_RISCO = ["risco", "acidente", "incendio", "fumaca", "choque", "queda", "vazamento", "ambiental"]
PALAVRAS_PARADA = ["parada", "parou", "parado", "linha parada", "sem producao"]


class ClassificadorRegras:
    origem = "regras"

    def classificar(self, titulo: str, descricao: str) -> Triagem:
        texto = _normalizar(f"{titulo} {descricao}")

        pontos = {d: sum(p in texto for p in palavras) for d, palavras in PALAVRAS_DISCIPLINA.items()}
        disciplina = max(pontos, key=pontos.get)
        if pontos[disciplina] == 0:
            disciplina = Disciplina.processo

        risco = any(p in texto for p in PALAVRAS_RISCO)
        parada = any(p in texto for p in PALAVRAS_PARADA)

        if risco:
            prioridade = Prioridade.critica
        elif parada:
            prioridade = Prioridade.alta
        elif "melhoria" in texto or "sugestao" in texto:
            prioridade = Prioridade.baixa
        else:
            prioridade = Prioridade.media

        return Triagem(
            prioridade=prioridade,
            disciplina=disciplina,
            risco_seguranca=risco,
            justificativa="Classificação automática por palavras-chave (sem IA).",
        )


# --- Classificador com LLM (Claude) ---

PROMPT_SISTEMA = """Você faz a triagem de demandas de engenharia de manutenção em uma \
planta de mineração e metalurgia. Para cada demanda, defina:

- prioridade:
  - critica: risco a pessoas ou ao meio ambiente, ou parada total de produção.
  - alta: perda parcial de produção ou risco de parada em dias.
  - media: falha sem impacto imediato na produção.
  - baixa: melhorias, sugestões, documentação.
- disciplina: a especialidade que deve executar o serviço.
- risco_seguranca: true só se o texto indicar risco real a pessoas ou ao meio ambiente.
- justificativa: uma ou duas frases, em português, citando o trecho que pesou na decisão.

Na dúvida entre duas prioridades, escolha a mais alta."""


class ClassificadorLLM:
    origem = "llm"

    def __init__(self, api_key: str, modelo: str, reserva: Classificador | None = None):
        self.cliente = anthropic.Anthropic(api_key=api_key)
        self.modelo = modelo
        self.reserva = reserva or ClassificadorRegras()

    def classificar(self, titulo: str, descricao: str) -> Triagem:
        try:
            resposta = self.cliente.messages.parse(
                model=self.modelo,
                max_tokens=2048,
                system=PROMPT_SISTEMA,
                # Classificação é uma tarefa simples: esforço baixo = mais rápido e barato.
                output_config={"effort": "low"},
                messages=[{"role": "user", "content": f"Título: {titulo}\n\nDescrição: {descricao}"}],
                output_format=Triagem,
            )
        except anthropic.APIError as erro:
            log.warning("Falha ao chamar o LLM, usando regras: %s", erro)
            return self.reserva.classificar(titulo, descricao)

        if resposta.stop_reason == "refusal" or resposta.parsed_output is None:
            log.warning("LLM não retornou triagem válida (%s), usando regras", resposta.stop_reason)
            return self.reserva.classificar(titulo, descricao)

        return resposta.parsed_output


def criar_classificador(api_key: str, modelo: str) -> Classificador:
    """Sem chave de API, o portal funciona só com regras (útil para estudar sem gastar)."""
    if api_key:
        return ClassificadorLLM(api_key=api_key, modelo=modelo)
    return ClassificadorRegras()
