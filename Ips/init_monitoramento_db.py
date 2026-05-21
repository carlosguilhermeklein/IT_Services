import sqlite3
import os

DB_FILE = r'c:\Serviços TI\ips\ip_manager.db'

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_monitoramento():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Tabela: Serviços Monitorados
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS servicos_monitorados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            endereco TEXT NOT NULL,
            tipo TEXT NOT NULL DEFAULT 'ping', -- ping ou porta
            porta INTEGER,
            status_atual TEXT DEFAULT 'Desconhecido',
            ultima_verificacao TEXT
        )
    ''')
    
    # Inserir alguns serviços de exemplo se a tabela estiver vazia
    cursor.execute('SELECT COUNT(*) FROM servicos_monitorados')
    count = cursor.fetchone()[0]
    if count == 0:
        servicos_iniciais = [
            ('Internet Pública (Google)', '8.8.8.8', 'ping', None),
            ('Internet Pública (Cloudflare)', '1.1.1.1', 'ping', None)
        ]
        cursor.executemany('INSERT INTO servicos_monitorados (nome, endereco, tipo, porta) VALUES (?, ?, ?, ?)', servicos_iniciais)
        print("Serviços de exemplo inseridos.")

    conn.commit()
    conn.close()
    print("Tabela 'servicos_monitorados' criada com sucesso.")

if __name__ == '__main__':
    init_monitoramento()
