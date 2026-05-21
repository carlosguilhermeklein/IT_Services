import sqlite3

DB_FILE = r'c:\Serviços TI\ips\ip_manager.db'

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def add_sistemas():
    conn = get_db_connection()
    
    ferramentas = {
        'nome': 'Ferramentas de Redes',
        'descricao': 'Ping, Port Scanner, WoL e Calculadora de Subredes.',
        'categoria': 'interno',
        'url': '/ferramentas',
        'icone': 'assets/computer.png',  # Icone padrão, já deve existir
        'check_url': '',
        'opcoes_submenu': ''
    }
    
    monitoramento = {
        'nome': 'Dashboard de Monitoramento',
        'descricao': 'Acompanhe o status e uptime dos serviços e servidores.',
        'categoria': 'monitoramento',
        'url': '/monitoramento',
        'icone': 'assets/server.png', # Pode não existir, mas o hub aceita
        'check_url': '',
        'opcoes_submenu': ''
    }
    
    for s in [ferramentas, monitoramento]:
        # Checa se já existe
        exists = conn.execute('SELECT 1 FROM sistemas_hub WHERE nome = ?', (s['nome'],)).fetchone()
        if not exists:
            conn.execute('''
                INSERT INTO sistemas_hub (nome, descricao, categoria, url, icone, check_url, opcoes_submenu)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (s['nome'], s['descricao'], s['categoria'], s['url'], s['icone'], s['check_url'], s['opcoes_submenu']))
            print(f"Sistema {s['nome']} inserido no Hub.")
        else:
            print(f"Sistema {s['nome']} já existe no Hub.")
            
    conn.commit()
    conn.close()

if __name__ == '__main__':
    add_sistemas()
