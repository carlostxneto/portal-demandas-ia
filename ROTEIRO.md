# Roteiro: 6 semanas para construir, testar e publicar o Projeto 1

Ritmo pensado: **15 a 20 horas por semana** (suposição: você estuda em tempo parcial, junto com a pós).
Cada semana termina com algo publicado no GitHub. Commits pequenos e frequentes contam muito para
recrutadores: mostram como você pensa.

Legenda: 📚 estudar · 🛠️ fazer · ✅ pronto quando

---

## Semana 1: Fundamentos e primeiro commit

📚 Estudar
- Python: tipos, funções, classes, `list`/`dict`, type hints, ambientes virtuais (`venv`).
- Git: `init`, `add`, `commit`, `branch`, `push`, `pull request`. Recomendo o curso gratuito
  "Git e GitHub" da Microsoft Learn ou o livro Pro Git (cap. 1 a 3).
- Ler, linha por linha, `app/schemas.py` e `app/triage.py` (a parte de regras).

🛠️ Fazer
1. Criar conta/perfil no GitHub caprichado (foto, bio "Engenheiro eletricista → AI Software Engineer").
2. Rodar o projeto na **Opção B** do README (sem Docker) e abrir `/docs`.
3. Rodar `pytest -v` e quebrar um teste de propósito para ver a falha.
4. Primeiro commit e push para um repositório **seu**.
5. Desafio: adicionar 3 palavras-chave novas em `PALAVRAS_DISCIPLINA` e um teste para elas.

✅ Pronto quando: repositório público com README, CI verde e seu primeiro PR mesclado.

---

## Semana 2: API, banco de dados e Docker

📚 Estudar
- HTTP (métodos, status 200/201/404/422), REST, JSON.
- FastAPI: tutorial oficial, seções "First Steps" até "Dependencies".
- SQL e SQLAlchemy 2.0 (você já conhece SQL Server, aproveite).
- Docker: imagem x container, `Dockerfile`, `docker compose`.

🛠️ Fazer
1. Subir tudo com `docker compose up --build` e conectar no Postgres com DBeaver.
2. **Nova feature**: `PATCH /demandas/{id}/status` (aberta → em_andamento → concluida), com validação
   de transição e testes.
3. **Nova feature**: campo `equipamento` (TAG, ex.: `TC-05`) na demanda.

✅ Pronto quando: as duas features em PRs separados, com testes, CI verde.

---

## Semana 3: Qualidade de engenharia

📚 Estudar
- Migrações de banco com **Alembic** (por que `create_all` não serve em produção).
- Testes: unidade x integração, fixtures, `parametrize`, cobertura (`pytest-cov`).
- Logging estruturado.

🛠️ Fazer
1. Trocar `create_all` por Alembic (primeira migração + migração do campo `equipamento`).
2. Adicionar `pytest-cov` ao CI e o badge de cobertura no README (meta: 85%+).
3. Paginação (`offset`/`limite`) e ordenação por prioridade.

✅ Pronto quando: `alembic upgrade head` cria o banco do zero e a cobertura aparece no CI.

---

## Semana 4: IA de verdade e avaliação (o coração do projeto)

📚 Estudar
- Como LLMs funcionam (tokens, contexto, custo), engenharia de prompt, saída estruturada.
- Documentação da Anthropic: "Structured outputs" e "Prompt engineering overview".
- Avaliação de modelos: acurácia, matriz de confusão, por que "parece bom" não basta.

🛠️ Fazer
1. Criar `ANTHROPIC_API_KEY` no Console da Anthropic (defina um limite de gasto baixo, ex.: US$ 5).
2. Montar `eval/dataset.jsonl` com **40 demandas reais** (anonimizadas, da sua experiência) e a
   classificação que você, como engenheiro, considera correta.
3. Script `eval/avaliar.py` que roda regras x LLM e imprime acurácia de prioridade e disciplina,
   e uma matriz de confusão.
4. Ajustar o prompt e registrar no README: "regras X%, LLM Y%". **Esse número é o que impressiona
   na entrevista.**
5. Registrar tokens usados e custo estimado por demanda.

✅ Pronto quando: tabela de resultados no README e o dataset versionado.

---

## Semana 5: Deploy e CI/CD

📚 Estudar
- Variáveis de ambiente e segredos no GitHub (`Settings → Secrets`).
- Um provedor com plano gratuito ou barato para containers + Postgres (Render, Railway ou Fly.io;
  confira os preços atuais antes, eles mudam).

🛠️ Fazer
1. Deploy da API + Postgres gerenciado. Link público no README.
2. Deploy automático quando o CI passa na `main`.
3. Proteger a API: chave simples no header (`X-API-Key`) e limite de requisições.

✅ Pronto quando: qualquer pessoa consegue abrir `/docs` do seu link e testar.

---

## Semana 6: Interface, observabilidade e vitrine

🛠️ Fazer
1. Front simples: página HTML com HTMX **ou** Streamlit, com formulário e lista filtrável.
2. Endpoint `/metricas` (demandas por prioridade, % triadas por IA x regras, custo acumulado).
3. GIF de 30 s da aplicação no README (ScreenToGif ou Peek).
4. Post no LinkedIn: problema real da indústria → solução → resultado da avaliação → link.

✅ Pronto quando: README conta a história em 60 segundos de leitura.

---

## Como falar deste projeto em entrevista

> "Na mineração, eu via demandas críticas esperando triagem manual. Construí uma API em FastAPI
> com Postgres que classifica cada demanda com um LLM usando saída estruturada, com um plano B por
> regras para não depender de serviço externo. Avaliei com 40 casos reais: as regras acertavam X%,
> o LLM Y%. Tem CI com testes contra Postgres real e deploy automático."

## Suposições que fiz (me corrija se não fizerem sentido)

- Você usa Windows ou Mac e pode instalar Docker Desktop e Python 3.13.
- Você quer repositório **público** no GitHub (portfólio precisa ser visível).
- O LLM é o Claude via API da Anthropic. Dá para trocar por outro provedor implementando a mesma
  interface `Classificador`; vale até como exercício extra.
- Disciplinas e critérios de prioridade vieram do contexto de manutenção industrial; ajuste à sua
  vivência real, isso deixa o projeto mais autêntico.
