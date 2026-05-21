import sqlite3
from werkzeug.security import generate_password_hash

DB_FILE = r'c:\Serviços TI\Ips\ip_manager.db'

def update_db():
    conn = sqlite3.connect(DB_FILE)
    
    # Criar tabela de usuários se não existir
    conn.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'admin'
        )
    ''')
    
    # Verificar se o usuário admin já existe
    cursor = conn.execute('SELECT * FROM usuarios WHERE username = "admin"')
    if not cursor.fetchone():
        # Cria usuário admin com senha admin
        hashed_pw = generate_password_hash('admin')
        conn.execute('INSERT INTO usuarios (username, password_hash, role) VALUES (?, ?, ?)', ('admin', hashed_pw, 'admin'))
        print("Usuário padrão 'admin' / 'admin' criado com sucesso.")
    else:
        print("Usuário admin já existe.")
        
    conn.commit()
    conn.close()
    
if __name__ == '__main__':
    update_db()
