import sqlite3
import os

DB_FILE = 'ip_manager.db'

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Tabela: Grupos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS grupos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cor TEXT NOT NULL,
            descricao TEXT
        )
    ''')
    
    # Tabela: Sub-redes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subredes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            rede_cidr TEXT NOT NULL UNIQUE,
            status TEXT DEFAULT 'Ativa'
        )
    ''')
    
    # Tabela: IPs
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subrede_id INTEGER NOT NULL,
            endereco_ip TEXT NOT NULL,
            status TEXT DEFAULT 'Livre', -- Livre, Ocupado, Reservado
            dispositivo TEXT,
            grupo_id INTEGER,
            data_atualizacao TEXT,
            FOREIGN KEY (subrede_id) REFERENCES subredes (id),
            FOREIGN KEY (grupo_id) REFERENCES grupos (id),
            UNIQUE(subrede_id, endereco_ip)
        )
    ''')
    
    # Tabela: Atividades Recentes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS atividades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT NOT NULL,
            endereco_ip TEXT,
            data_hora TEXT NOT NULL,
            tipo TEXT -- Ocupado, Livre, Criacao, Delecao
        )
    ''')

    # Inserir alguns dados iniciais se vazio (Grupos Padrões do Print)
    cursor.execute('SELECT COUNT(*) FROM grupos')
    count = cursor.fetchone()[0]
    if count == 0:
        grupos_iniciais = [
            ('broadcast', '#000000', 'Endereço de Broadcast'),
            ('Telefones', '#ec4899', 'Telefonia IP'),
            ('Cameras', '#06b6d4', 'CFTV'),
            ('DVR', '#166534', 'Gravadores de Câmeras'),
            ('Periféricos de Rede', '#1e3a8a', 'Roteadores e outros'),
            ('IDRAC', '#6b7280', 'Gerenciamento Dell'),
            ('PCs', '#ef4444', 'Estações de Trabalho'),
            ('Servidores', '#f97316', 'Servidores Físicos/VMs'),
            ('Switchs', '#eab308', 'Equipamentos L2/L3'),
            ('Impressoras', '#7e22ce', 'Multifuncionais e Impressoras'),
            ('Aps', '#d946ef', 'Access Points Wi-Fi')
        ]
        cursor.executemany('INSERT INTO grupos (nome, cor, descricao) VALUES (?, ?, ?)', grupos_iniciais)
        print(f"{len(grupos_iniciais)} grupos padrão criados.")

    conn.commit()
    conn.close()
    print("Banco de dados inicializado com sucesso.")

if __name__ == '__main__':
    init_db()
