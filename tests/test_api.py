DEMANDA = {
    "titulo": "Disjuntor desarmando no CCM 3",
    "descricao": "O disjuntor do motor da correia TC-05 desarma a cada 2 horas.",
    "solicitante": "Operação Britagem",
    "area": "Britagem",
}


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_criar_demanda_grava_triagem(client):
    r = client.post("/demandas", json=DEMANDA)
    assert r.status_code == 201
    corpo = r.json()
    assert corpo["id"] > 0
    assert corpo["prioridade"] == "alta"
    assert corpo["disciplina"] == "eletrica"
    assert corpo["origem_triagem"] == "falso"
    assert corpo["status"] == "aberta"


def test_validacao_rejeita_titulo_curto(client):
    r = client.post("/demandas", json={**DEMANDA, "titulo": "ab"})
    assert r.status_code == 422


def test_listar_e_filtrar(client):
    client.post("/demandas", json=DEMANDA)
    client.post("/demandas", json={**DEMANDA, "titulo": "Outra demanda elétrica"})

    todas = client.get("/demandas").json()
    assert len(todas) == 2

    assert len(client.get("/demandas", params={"prioridade": "alta"}).json()) == 2
    assert client.get("/demandas", params={"prioridade": "baixa"}).json() == []


def test_obter_inexistente_retorna_404(client):
    assert client.get("/demandas/999").status_code == 404
