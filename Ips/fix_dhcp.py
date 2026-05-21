import sqlite3
import os

db_path = r'c:\Serviços TI\ips\ip_manager.db'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("UPDATE ips SET status='DHCP' WHERE status='Reservado' AND dispositivo='DHCP'")
    conn.commit()
    print(f"Updated {cursor.rowcount} rows to DHCP status.")
    conn.close()
else:
    print("Database not found.")
