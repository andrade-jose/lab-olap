# Lab 5: Processamento Analítico Massivo (OLAP) e Pipelines de Dados

Pipeline analítico de alta performance para processamento de logs em larga escala.

## Arquitetura
[Gerador] → Polars → DuckDB (transformação) → ClickHouse → FastAPI → Swagger

## Tecnologias
- **Polars** — geração e manipulação de dados em memória com processamento paralelo
- **DuckDB** — transformação analítica com SQL direto sobre DataFrames
- **ClickHouse** — banco OLAP colunar para analytics em tempo real
- **FastAPI** — API REST para exposição dos analytics
- **Docker Compose** — orquestração do ClickHouse

## Como rodar

### 1. Sobe o ClickHouse
```bash
docker compose up -d
```

### 2. Instala dependências
```bash
conda create -n lab-olap python=3.11 -y
conda activate lab-olap
pip install fastapi uvicorn duckdb polars clickhouse-connect faker pyarrow pandas
```

### 3. Cria a tabela
```bash
python setup_db.py
```

### 4. Gera e ingere os logs
```bash
python gerar_logs.py
```

### 5. Consulta via terminal
```bash
python analytics.py
```

### 6. Sobe a API
```bash
uvicorn api:app --reload --port 8001
```

### 7. Acessa o Swagger
http://localhost:8001/docs

## Endpoints
- `GET /analytics/niveis` — total de logs por nível
- `GET /analytics/endpoints` — endpoints mais lentos
- `GET /analytics/erros` — taxa de erro por endpoint
- `GET /analytics/volume` — volume de requisições por hora

## Estrutura
lab-olap/
├── docker-compose.yml   # ClickHouse
├── setup_db.py          # Criação da tabela
├── gerar_logs.py        # Gerador + pipeline DuckDB → ClickHouse
├── analytics.py         # Consultas via terminal
└── api.py               # API FastAPI