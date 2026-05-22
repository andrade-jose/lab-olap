from fastapi import FastAPI
import clickhouse_connect

app = FastAPI(title="Analytics API")

def get_client():
    return clickhouse_connect.get_client(
        host="localhost", port=8123,
        username="admin", password="admin123"
    )

@app.get("/analytics/niveis")
def logs_por_nivel():
    client = get_client()
    result = client.query("SELECT nivel, count() as total FROM logs GROUP BY nivel ORDER BY total DESC")
    return [{"nivel": r[0], "total": r[1]} for r in result.result_rows]

@app.get("/analytics/endpoints")
def endpoints_mais_lentos():
    client = get_client()
    result = client.query("""
        SELECT endpoint, round(avg(duracao_ms), 0) as media_ms, count() as requisicoes
        FROM logs GROUP BY endpoint ORDER BY media_ms DESC
    """)
    return [{"endpoint": r[0], "media_ms": r[1], "requisicoes": r[2]} for r in result.result_rows]

@app.get("/analytics/erros")
def taxa_de_erros():
    client = get_client()
    result = client.query("""
        SELECT 
            endpoint,
            countIf(status_code >= 400) as erros,
            count() as total,
            round(countIf(status_code >= 400) / count() * 100, 1) as taxa_erro
        FROM logs GROUP BY endpoint ORDER BY taxa_erro DESC
    """)
    return [{"endpoint": r[0], "erros": r[1], "total": r[2], "taxa_erro": r[3]} for r in result.result_rows]

@app.get("/analytics/volume")
def volume_por_hora():
    client = get_client()
    result = client.query("""
        SELECT toHour(timestamp) as hora, count() as total
        FROM logs GROUP BY hora ORDER BY hora
    """)
    return [{"hora": r[0], "total": r[1]} for r in result.result_rows]