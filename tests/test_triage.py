from types import SimpleNamespace

import anthropic
import httpx
import pytest

from app.schemas import Disciplina, Prioridade, Triagem
from app.triage import ClassificadorLLM, ClassificadorRegras, criar_classificador

regras = ClassificadorRegras()


@pytest.mark.parametrize(
    ("titulo", "descricao", "prioridade", "disciplina"),
    [
        ("Fumaça no painel", "Saindo fumaça do painel elétrico da subestação 2", Prioridade.critica, Disciplina.eletrica),
        ("Transformador aquecendo", "TR-02 do transformador com temperatura alta", Prioridade.media, Disciplina.eletrica),
        ("moinho em alarme", "Vibração elevada no moinho", Prioridade.media, Disciplina.mecanica),
        ("Britador parado", "Britador primário travou", Prioridade.alta, Disciplina.mecanica),
        ("Linha parada", "CLP da linha 1 em falha, linha parada desde 6h", Prioridade.alta, Disciplina.automacao),
        ("Vibração na bomba", "Bomba B-101 com vibração acima do normal no mancal", Prioridade.media, Disciplina.mecanica),
        ("Sugestão de melhoria", "Sugestão: novo dashboard no PIMS para a rede da usina", Prioridade.baixa, Disciplina.ti_ot),
        ("Sensor de nível com falha", "Sensor de nível do silo oscilando", Prioridade.media, Disciplina.instrumentacao),
    ],
)
def test_regras(titulo, descricao, prioridade, disciplina):
    t = regras.classificar(titulo, descricao)
    assert t.prioridade == prioridade
    assert t.disciplina == disciplina


def test_sem_chave_usa_regras():
    assert isinstance(criar_classificador("", "claude-opus-5-5"), ClassificadorRegras)


def _llm_com_resposta(monkeypatch, resposta=None, erro=None):
    clf = ClassificadorLLM(api_key="chave-falsa", modelo="claude-opus-5-5")

    def parse_falso(**kwargs):
        # Garante que pedimos saída estruturada no formato certo
        assert kwargs["output_format"] is Triagem
        if erro:
            raise erro
        return resposta

    monkeypatch.setattr(clf.cliente.messages, "parse", parse_falso)
    return clf


def test_llm_retorna_saida_estruturada(monkeypatch):
    esperado = Triagem(
        prioridade=Prioridade.critica,
        disciplina=Disciplina.instrumentacao,
        risco_seguranca=True,
        justificativa="Transmissor de gás com leitura travada.",
    )
    resposta = SimpleNamespace(stop_reason="end_turn", parsed_output=esperado)
    clf = _llm_com_resposta(monkeypatch, resposta=resposta)
    assert clf.classificar("Transmissor de gás", "Leitura travada em zero") == esperado


def test_llm_com_erro_cai_para_regras(monkeypatch):
    erro = anthropic.APIConnectionError(request=httpx.Request("POST", "https://api.anthropic.com"))
    clf = _llm_com_resposta(monkeypatch, erro=erro)
    t = clf.classificar("Linha parada", "CLP em falha, linha parada")
    assert t.prioridade == Prioridade.alta
    assert "sem IA" in t.justificativa


def test_llm_recusa_cai_para_regras(monkeypatch):
    resposta = SimpleNamespace(stop_reason="refusal", parsed_output=None)
    clf = _llm_com_resposta(monkeypatch, resposta=resposta)
    assert "sem IA" in clf.classificar("Painel", "Painel com problema").justificativa
