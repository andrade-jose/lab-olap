import clickhouse_connect

client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="admin",
    password="admin123"
)

client.command("""
CREATE TABLE IF NOT EXISTS logs (
    timestamp   DateTime,
    nivel       String,
    endpoint    String,
    status_code UInt16,
    duracao_ms  UInt32,
    usuario_id  String,
    mensagem    String
) ENGINE = MergeTree()
ORDER BY timestamp
""")

print("✅ Tabela logs criada no ClickHouse!")