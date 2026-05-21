import sqlite3
import os
import json
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IP_MANAGER_DB = os.path.join(BASE_DIR, 'Ips', 'ip_manager.db')
LINHAS_DB = os.path.join(BASE_DIR, 'Linhas', 'linhas.db')

def init_ip_manager():
    conn = sqlite3.connect(IP_MANAGER_DB)
    c = conn.cursor()

    # Tabela: usuários
    c.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    ''')

    # Criação do usuário admin padrão
    c.execute('SELECT COUNT(*) FROM usuarios')
    if c.fetchone()[0] == 0:
        hashed_pw = generate_password_hash('admin')
        c.execute('INSERT INTO usuarios (username, password_hash, role) VALUES (?, ?, ?)', ('admin', hashed_pw, 'admin'))
        print("Usuário 'admin' com senha 'admin' criado.")

    # Tabela: sistemas_hub
    c.execute('''
        CREATE TABLE IF NOT EXISTS sistemas_hub (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            descricao TEXT,
            categoria TEXT,
            url TEXT,
            icone TEXT,
            check_url TEXT,
            opcoes_submenu TEXT
        )
    ''')

    # Inserção dos Sistemas Core Padrão
    c.execute('SELECT COUNT(*) FROM sistemas_hub')
    if c.fetchone()[0] == 0:
        sistemas_core = [
            ("IP Management", "Gestão de IPs", "infra", "/ips", "assets/ip.png", "", None),
            ("Linhas Telefônicas", "Mobile Control", "operadoras", "/linhas/dashboard", "assets/linhas.png", "", None),
            ("Monitoramento", "Status de Recursos", "monitoramento", "/monitoramento", "assets/grafana.svg", "", None),
            ("Ferramentas", "Ferramentas de Rede", "infra", "/ferramentas", "assets/computer.png", "", None),
            ("Agentes de IA", "Inteligência Artificial", "outros", "/agentes", "assets/IA/gemini-icon-logo.svg", "", None)
        ]
        c.executemany('''
            INSERT INTO sistemas_hub (nome, descricao, categoria, url, icone, check_url, opcoes_submenu)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', sistemas_core)
        print("Sistemas nativos do Hub inseridos no banco.")

    # Tabela: grupos
    c.execute('''
        CREATE TABLE IF NOT EXISTS grupos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cor TEXT NOT NULL,
            descricao TEXT
        )
    ''')

    # Tabela: subredes
    c.execute('''
        CREATE TABLE IF NOT EXISTS subredes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            rede_cidr TEXT NOT NULL UNIQUE,
            descricao TEXT,
            ip_inicial_dhcp TEXT,
            ip_final_dhcp TEXT,
            localizacao TEXT,
            vlan_id TEXT
        )
    ''')

    # Tabela: ips
    c.execute('''
        CREATE TABLE IF NOT EXISTS ips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subrede_id INTEGER NOT NULL,
            endereco_ip TEXT NOT NULL,
            status TEXT DEFAULT 'Livre',
            dispositivo TEXT,
            endereco_mac TEXT,
            observacoes TEXT,
            grupo_id INTEGER,
            data_atualizacao TEXT,
            FOREIGN KEY (subrede_id) REFERENCES subredes(id),
            FOREIGN KEY (grupo_id) REFERENCES grupos(id)
        )
    ''')

    # Tabela: atividades
    c.execute('''
        CREATE TABLE IF NOT EXISTS atividades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT NOT NULL,
            endereco_ip TEXT,
            data_hora TEXT NOT NULL,
            tipo TEXT
        )
    ''')

    # Tabela: servicos_monitorados
    c.execute('''
        CREATE TABLE IF NOT EXISTS servicos_monitorados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            endereco TEXT NOT NULL,
            tipo TEXT NOT NULL DEFAULT 'ping',
            porta INTEGER,
            status_atual TEXT DEFAULT 'Desconhecido',
            ultima_verificacao TEXT
        )
    ''')

    conn.commit()
    conn.close()
    print("Banco de dados principal (ip_manager.db) inicializado.")

def init_linhas():
    # Garantir que a pasta Linhas existe caso não esteja lá
    os.makedirs(os.path.dirname(LINHAS_DB), exist_ok=True)
    
    conn = sqlite3.connect(LINHAS_DB)
    c = conn.cursor()

    c.execute('''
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

    c.execute('''
        CREATE TABLE IF NOT EXISTS centros_custo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL,
            nome TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()
    print("Banco de dados de linhas (linhas.db) inicializado.")

if __name__ == '__main__':
    print("Iniciando configuração dos bancos de dados...")
    
    # Criar diretórios se não existirem
    os.makedirs(os.path.dirname(IP_MANAGER_DB), exist_ok=True)
    os.makedirs(os.path.dirname(LINHAS_DB), exist_ok=True)
    
    init_ip_manager()
    init_linhas()
    print("Configuração concluída. O sistema está pronto para rodar.")
