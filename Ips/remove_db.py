import sqlite3
conn = sqlite3.connect(r'c:\Serviços TI\ips\ip_manager.db')
conn.execute("DELETE FROM sistemas_hub WHERE url IN ('/ferramentas', '/monitoramento')")
conn.commit()
conn.close()
print("Removido com sucesso.")
