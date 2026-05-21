import sqlite3

DB_FILE = 'ip_manager.db'

def update_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Adicionar novas colunas na tabela subredes, ignorando se já existirem
    try:
        cursor.execute('ALTER TABLE subredes ADD COLUMN descricao TEXT')
        cursor.execute('ALTER TABLE subredes ADD COLUMN ip_inicial_dhcp TEXT')
        cursor.execute('ALTER TABLE subredes ADD COLUMN ip_final_dhcp TEXT')
        cursor.execute('ALTER TABLE subredes ADD COLUMN localizacao TEXT')
        cursor.execute('ALTER TABLE subredes ADD COLUMN vlan_id TEXT')
        print("Colunas adicionadas na tabela subredes.")
    except sqlite3.OperationalError as e:
        print(f"Colunas de subredes já existem ou erro: {e}")

    # Adicionar novas colunas na tabela ips
    try:
        cursor.execute('ALTER TABLE ips ADD COLUMN endereco_mac TEXT')
        cursor.execute('ALTER TABLE ips ADD COLUMN observacoes TEXT')
        print("Colunas adicionadas na tabela ips.")
    except sqlite3.OperationalError as e:
        print(f"Colunas de ips já existem ou erro: {e}")

    conn.commit()
    conn.close()

if __name__ == '__main__':
    update_db()
