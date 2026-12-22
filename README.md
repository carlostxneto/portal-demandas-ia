# Portal de Demandas de Engenharia com Triagem por IA

API que recebe demandas de manutenção de uma planta industrial (mineração e metalurgia) e usa um LLM
para classificar **prioridade**, **disciplina** e **risco de segurança**, com justificativa.
Se a IA falhar ou não estiver configurada, um classificador por regras assume.

> Projeto 1 do meu portfólio de AI Software Engineering. Une 11 anos de engenharia de manutenção
> com desenvolvimento de software e IA aplicada.

![CI](https://github.com/SEU_USUARIO/portal-demandas-ia/actions/workflows/ci.yml/badge.svg)

## O problema

Em plantas industriais, as demandas chegam por e-mail, rádio e planilha. Alguém precisa ler cada
uma, decidir a urgência e mandar para a equipe certa. Isso atrasa o atendimento de itens críticos
e depende da experiência de quem faz a triagem.

## A solução

```
Solicitante ──POST /demandas──▶ FastAPI ──▶ Classificador ──▶ Postgres
                                              │
                                   ┌──────────┴──────────┐
                                   ▼                     ▼
                          Claude (saída estruturada)   Regras (plano B)
```

- **Saída estruturada**: o LLM é obrigado a responder no formato do modelo `Triagem` (Pydantic).
  Nada de "parsear texto livre".
- **Plano B**: erro de rede, recusa ou falta de chave → regras por palavra-chave. O portal nunca para.
- **Testável**: a IA é injetada como dependência. Os testes usam um classificador falso, sem custo.

## Stack

Python 3.13 · FastAPI · Pydantic v2 · SQLAlchemy 2 · PostgreSQL 17 · Docker Compose ·
Anthropic SDK (Claude) · pytest · ruff · GitHub Actions

## Como rodar

### Opção A: Docker (recomendado)

```bash
cp .env.example .env          # opcional: coloque sua ANTHROPIC_API_KEY
docker compose up --build
```

Abra http://localhost:8000/docs para testar a API no navegador (Swagger).

### Opção B: local, sem Docker

```bash
python -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload # usa SQLite se DATABASE_URL não estiver definido
```

### Testes e lint

```bash
pytest -v
ruff check . && ruff format --check .
```

## Exemplo

```bash
curl -X POST localhost:8000/demandas -H "content-type: application/json" -d '{
  "titulo": "Fumaça no painel do CCM",
  "descricao": "Operador viu fumaça saindo do painel elétrico da subestação 2",
  "solicitante": "Turno A"
}'
```

```json
{
  "id": 1,
  "prioridade": "critica",
  "disciplina": "eletrica",
  "risco_seguranca": true,
  "justificativa": "...",
  "origem_triagem": "llm",
  "status": "aberta"
}
```

## Endpoints

| Método | Rota | O que faz |
|---|---|---|
| GET | `/health` | Verifica se a API está no ar |
| POST | `/demandas` | Cria demanda e faz a triagem |
| GET | `/demandas?prioridade=&disciplina=&limite=` | Lista com filtros |
| GET | `/demandas/{id}` | Detalhe de uma demanda |

## Estrutura

```
app/
  config.py     variáveis de ambiente (segredos fora do código)
  database.py   conexão SQLAlchemy
  models.py     tabela "demandas"
  schemas.py    contratos Pydantic (entrada, saída e formato exigido do LLM)
  triage.py     classificador LLM + classificador por regras
  main.py       rotas FastAPI
tests/          pytest (SQLite local, Postgres real no CI)
.github/workflows/ci.yml   lint + testes + build Docker a cada push
```

## Decisões técnicas

- **Por que saída estruturada?** Garante que a resposta do modelo sempre vira um objeto válido.
- **Por que esforço `low`?** Classificação é tarefa simples: mais rápido e mais barato.
- **Por que um plano B?** Em operação industrial, a triagem não pode depender de um serviço externo.

## Próximos passos

Veja [ROTEIRO.md](ROTEIRO.md).
