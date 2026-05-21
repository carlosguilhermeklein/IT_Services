import sqlite3
import os

DB_FILE = r'c:\Serviços TI\Ips\linhas.db'

def init_linhas_db():
    conn = sqlite3.connect(DB_FILE)
    
    # Criar tabela de linhas móveis
    conn.execute('''
        CREATE TABLE IF NOT EXISTS linhas_moveis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero TEXT NOT NULL,
            valor_mensal REAL NOT NULL,
            responsavel TEXT NOT NULL,
            centro_custo TEXT NOT NULL,
            status TEXT DEFAULT 'Ativo',
            operadora TEXT NOT NULL,
            data_ativacao TEXT,
            status_auditoria TEXT DEFAULT 'Pendente',
            ultima_edicao TEXT
        )
    ''')
    
    # Criar tabela de centros de custo se o usuário quiser futuramente (por enquanto vamos usar a string direto na tabela)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS centros_custo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL,
            nome TEXT NOT NULL
        )
    ''')

    # Mock Data
    cursor = conn.execute('SELECT COUNT(*) FROM linhas_moveis')
    if cursor.fetchone()[0] == 0:
        linhas_mock = [
            ('51983090051', 39.99, 'Alderi', '2200 - Marketing', 'Ativo', 'Claro', '2025-01-10', 'Pendente', 'DB'),
            ('51984669644', 39.99, 'Tais Werle', '3110 - Gerencia de Producao', 'Ativo', 'Tim', '2025-02-15', 'OK', 'Carlos Klein'),
            ('51982080168', 39.99, 'Ales Freitas', '2100 - Administracao de Vendas', 'Ativo', 'Tim', '2025-03-20', 'Alterado', 'Carlos Klein'),
            ('51982940084', 39.99, 'Carlos', '1700 - TI', 'Ativo', 'Tim', '2025-04-05', 'Pendente', 'Carlos Klein'),
            ('51982490044', 39.99, 'SAC', '2200 - Marketing', 'Ativo', 'Tim', '2025-04-10', 'Excluir', 'Carlos Klein'),
            ('51981460105', 79.98, 'Guilherme prado', '3110 - Gerencia de Producao', 'Inativo', 'Claro', '2025-04-15', 'Pendente', 'Carlos Klein'),
        ]
        conn.executemany('''
            INSERT INTO linhas_moveis (numero, valor_mensal, responsavel, centro_custo, status, operadora, data_ativacao, status_auditoria, ultima_edicao)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', linhas_mock)
        print("Banco linhas.db criado e populado com sucesso.")
    else:
        print("Banco linhas.db já existe.")
        
    conn.commit()
    conn.close()
    
if __name__ == '__main__':
    init_linhas_db()
