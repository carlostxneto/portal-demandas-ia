DEMANDA = {
    "titulo": "Disjuntor desarmando no CCM 3",
    "descricao": "O disjuntor do motor da correia TC-05 desarma a cada 2 horas.",
    "solicitante": "Operação Britagem",
    "area": "Britagem",
    "equipamento": "TC-05",
}


def test_grava_equipamento(client):
    r = client.post("/demandas", json=DEMANDA)
    assert r.status_code == 201
    assert r.json()["equipamento"] == "TC-05"


def test_equipamento_e_opcional(client):
    sem_tag = {k: v for k, v in DEMANDA.items() if k != "equipamento"}
    r = client.post("/demandas", json=sem_tag)
    assert r.status_code == 201
    assert r.json()["equipamento"] is None


def test_equipamento_com_formato_invalido_retorna_422(client):
    r = client.post("/demandas", json={**DEMANDA, "equipamento": "correia 5"})
    assert r.status_code == 422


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


def test_fluxo_de_status(client):
    id_ = client.post("/demandas", json=DEMANDA).json()["id"]

    r = client.patch(f"/demandas/{id_}/status", json={"status": "em_andamento"})
    assert r.status_code == 200
    assert r.json()["status"] == "em_andamento"

    r = client.patch(f"/demandas/{id_}/status", json={"status": "concluida"})
    assert r.json()["status"] == "concluida"


def test_transicao_invalida_retorna_409(client):
    id_ = client.post("/demandas", json=DEMANDA).json()["id"]
    r = client.patch(f"/demandas/{id_}/status", json={"status": "concluida"})
    assert r.status_code == 409


def test_status_desconhecido_retorna_422(client):
    id_ = client.post("/demandas", json=DEMANDA).json()["id"]
    r = client.patch(f"/demandas/{id_}/status", json={"status": "pausada"})
    assert r.status_code == 422


def test_patch_em_demanda_inexistente_retorna_404(client):
    r = client.patch("/demandas/999/status", json={"status": "em_andamento"})
    assert r.status_code == 404


def test_cancelar_demanda_aberta(client):
    id_ = client.post("/demandas", json=DEMANDA).json()["id"]
    r = client.patch(f"/demandas/{id_}/status", json={"status": "cancelada"})
    assert r.status_code == 200
    assert r.json()["status"] == "cancelada"


def test_nao_cancela_demanda_concluida(client):
    id_ = client.post("/demandas", json=DEMANDA).json()["id"]
    client.patch(f"/demandas/{id_}/status", json={"status": "em_andamento"})
    client.patch(f"/demandas/{id_}/status", json={"status": "concluida"})
    r = client.patch(f"/demandas/{id_}/status", json={"status": "cancelada"})
    assert r.status_code == 409


def test_reabrir_demanda_cancelada(client):
    id_ = client.post("/demandas", json=DEMANDA).json()["id"]
    client.patch(f"/demandas/{id_}/status", json={"status": "cancelada"})
    r = client.patch(f"/demandas/{id_}/status", json={"status": "aberta"})
    assert r.status_code == 200


def test_filtrar_por_equipamento(client):
    client.post("/demandas", json={**DEMANDA, "equipamento": "TC-05"})
    client.post("/demandas", json={**DEMANDA, "equipamento": "BB-101"})

    r = client.get("/demandas", params={"equipamento": "TC-05"})
    assert r.status_code == 200
    resultado = r.json()
    assert len(resultado) == 1
    assert resultado[0]["equipamento"] == "TC-05"
