import clickhouse_connect

client = clickhouse_connect.get_client(
    host="localhost", port=8123,
    username="admin", password="admin123"
)

print("📊 PAINEL DE ANALYTICS\n")

# 1. Total de logs por nível
print("── Logs por nível ──")
result = client.query("SELECT nivel, count() as total FROM logs GROUP BY nivel ORDER BY total DESC")
for row in result.result_rows:
    print(f"  {row[0]:<10} {row[1]:>8,}")

# 2. Endpoints mais lentos
print("\n── Top 5 endpoints mais lentos (média ms) ──")
result = client.query("""
    SELECT endpoint, round(avg(duracao_ms), 0) as media_ms, count() as requisicoes
    FROM logs GROUP BY endpoint ORDER BY media_ms DESC LIMIT 5
""")
for row in result.result_rows:
    print(f"  {row[0]:<25} {row[1]:>8} ms   ({row[2]:,} req)")

# 3. Taxa de erros por endpoint
print("\n── Taxa de erro por endpoint ──")
result = client.query("""
    SELECT 
        endpoint,
        countIf(status_code >= 400) as erros,
        count() as total,
        round(countIf(status_code >= 400) / count() * 100, 1) as taxa_erro
    FROM logs GROUP BY endpoint ORDER BY taxa_erro DESC
""")
for row in result.result_rows:
    print(f"  {row[0]:<25} {row[3]:>5}% de erro ({row[1]:,}/{row[2]:,})")

# 4. Volume por hora
print("\n── Volume de requisições por hora ──")
result = client.query("""
    SELECT toHour(timestamp) as hora, count() as total
    FROM logs GROUP BY hora ORDER BY hora
""")
for row in result.result_rows:
    barra = "█" * (row[1] // 500)
    print(f"  {row[0]:>2}h {barra} {row[1]:,}")