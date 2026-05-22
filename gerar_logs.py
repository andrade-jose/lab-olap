import duckdb
import polars as pl
from faker import Faker
import random
from datetime import datetime, timedelta
import clickhouse_connect

fake = Faker("pt_BR")

ENDPOINTS = ["/api/usuarios", "/api/produtos", "/api/pedidos", "/api/pagamentos", "/api/relatorios"]
NIVEIS = ["INFO", "WARNING", "ERROR", "DEBUG"]
PESOS = [0.6, 0.2, 0.1, 0.1]

def gerar_logs(quantidade: int = 100_000) -> pl.DataFrame:
    print(f"⚙️ Gerando {quantidade:,} logs...")
    
    agora = datetime.now()
    dados = {
        "timestamp": [agora - timedelta(seconds=random.randint(0, 86400)) for _ in range(quantidade)],
        "nivel": random.choices(NIVEIS, weights=PESOS, k=quantidade),
        "endpoint": [random.choice(ENDPOINTS) for _ in range(quantidade)],
        "status_code": [random.choice([200, 200, 200, 201, 400, 404, 500]) for _ in range(quantidade)],
        "duracao_ms": [random.randint(10, 5000) for _ in range(quantidade)],
        "usuario_id": [fake.uuid4()[:8] for _ in range(quantidade)],
        "mensagem": [fake.sentence() for _ in range(quantidade)],
    }
    
    df = pl.DataFrame(dados)
    print(f"✅ {quantidade:,} logs gerados!")
    return df

def transformar_com_duckdb(df: pl.DataFrame) -> pl.DataFrame:
    print("🦆 Transformando com DuckDB...")
    
    con = duckdb.connect()
    con.register("logs_raw", df.to_arrow())
    
    resultado = con.execute("""
        SELECT 
            timestamp,
            nivel,
            endpoint,
            status_code,
            duracao_ms,
            usuario_id,
            mensagem,
            CASE 
                WHEN duracao_ms < 100 THEN 'rapido'
                WHEN duracao_ms < 1000 THEN 'normal'
                ELSE 'lento'
            END as performance
        FROM logs_raw
        WHERE nivel != 'DEBUG'
    """).pl()
    
    print(f"✅ {len(resultado):,} logs após transformação!")
    return resultado

def salvar_no_clickhouse(df: pl.DataFrame):
    print("💾 Salvando no ClickHouse...")
    
    client = clickhouse_connect.get_client(
        host="localhost", port=8123,
        username="admin", password="admin123"
    )
    
    # Remove coluna extra antes de inserir
    df_insert = df.drop("performance")
    client.insert_df("logs", df_insert.to_pandas())
    print(f"✅ {len(df_insert):,} logs salvos no ClickHouse!")

if __name__ == "__main__":
    df_raw = gerar_logs(100_000)
    df_transformado = transformar_com_duckdb(df_raw)
    salvar_no_clickhouse(df_transformado)
    print("\n🎉 Pipeline completo!")