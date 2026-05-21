import sqlite3
import os
import ipaddress
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__, static_folder='.', static_url_path='', template_folder='templates')
app.secret_key = 'ip_manager_secret_key'
app.permanent_session_lifetime = timedelta(days=30)

DB_FILE = os.path.join(BASE_DIR, 'Ips', 'ip_manager.db')

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def log_activity(descricao, ip, tipo):
    conn = get_db_connection()
    data_hora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn.execute('INSERT INTO atividades (descricao, endereco_ip, data_hora, tipo) VALUES (?, ?, ?, ?)', (descricao, ip, data_hora, tipo))
    conn.commit()
    conn.close()


def atualizar_ips_dhcp(conn, subrede_id, ip_inicial_dhcp, ip_final_dhcp):
    # Remove a marcação de DHCP dos IPs que a possuíam
    conn.execute('''
        UPDATE ips 
        SET status = 'Livre', dispositivo = NULL
        WHERE subrede_id = ? AND status = 'DHCP'
    ''', (subrede_id,))
    
    if ip_inicial_dhcp and ip_final_dhcp:
        try:
            start_ip = ipaddress.IPv4Address(ip_inicial_dhcp.strip())
            end_ip = ipaddress.IPv4Address(ip_final_dhcp.strip())
            
            ips = conn.execute('SELECT id, endereco_ip FROM ips WHERE subrede_id = ?', (subrede_id,)).fetchall()
            
            for ip in ips:
                try:
                    ip_obj = ipaddress.IPv4Address(ip['endereco_ip'])
                    if start_ip <= ip_obj <= end_ip:
                        conn.execute('''
                            UPDATE ips 
                            SET status = 'DHCP', dispositivo = 'DHCP' 
                            WHERE id = ?
                        ''', (ip['id'],))
                except ValueError:
                    pass
        except ValueError:
            pass


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM usuarios WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session.permanent = True
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('hub_index'))
        else:
            flash('Usuário ou senha inválidos.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/usuarios')
@login_required
def usuarios():
    conn = get_db_connection()
    users = conn.execute('SELECT id, username, role FROM usuarios').fetchall()
    conn.close()
    return render_template('usuarios.html', usuarios=users)

@app.route('/usuarios/novo', methods=['POST'])
@login_required
def novo_usuario():
    username = request.form['username']
    password = request.form['password']
    hashed = generate_password_hash(password)
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO usuarios (username, password_hash, role) VALUES (?, ?, ?)', (username, hashed, 'admin'))
        conn.commit()
        flash('Usuário criado com sucesso.', 'success')
    except sqlite3.IntegrityError:
        flash('Nome de usuário já existe.', 'danger')
    conn.close()
    return redirect(request.referrer or url_for('hub_index'))

@app.route('/usuarios/deletar/<int:id>', methods=['POST'])
@login_required
def deletar_usuario(id):
    conn = get_db_connection()
    user = conn.execute('SELECT username FROM usuarios WHERE id = ?', (id,)).fetchone()
    if user and user['username'] != 'admin':
        conn.execute('DELETE FROM usuarios WHERE id = ?', (id,))
        conn.commit()
        flash('Usuário deletado.', 'success')
    else:
        flash('Não é possível deletar o administrador principal.', 'danger')
    conn.close()
    return redirect(request.referrer or url_for('hub_index'))

@app.route('/usuarios/senha/<int:id>', methods=['POST'])
@login_required
def alterar_senha(id):
    new_password = request.form['new_password']
    hashed = generate_password_hash(new_password)
    
    conn = get_db_connection()
    conn.execute('UPDATE usuarios SET password_hash = ? WHERE id = ?', (hashed, id))
    conn.commit()
    conn.close()
    
    flash('Senha atualizada com sucesso!', 'success')
    return redirect(request.referrer or url_for('hub_index'))

@app.route('/')
@login_required
def hub_index():
    conn = get_db_connection()
    users = conn.execute('SELECT id, username, role FROM usuarios').fetchall()
    
    # Busca os sistemas de forma que possamos passar pra template como dicionário (dict(row))
    sistemas_raw = conn.execute('SELECT * FROM sistemas_hub ORDER BY id').fetchall()
    sistemas = [dict(s) for s in sistemas_raw]
    
    conn.close()
    
    assets_dir = os.path.join(BASE_DIR, 'assets')
    try:
        icones_disponiveis = sorted([f for f in os.listdir(assets_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.svg', '.jfif'))])
    except:
        icones_disponiveis = []
        
    with open(os.path.join(BASE_DIR, 'index.html'), 'r', encoding='utf-8') as f:
        html = f.read()
        
    from flask import render_template_string, make_response
    import json
    
    response = make_response(render_template_string(html, usuarios=users, sistemas=sistemas, icones_disponiveis=icones_disponiveis, session=session, json=json))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

@app.route('/sistemas/novo', methods=['POST'])
@login_required
def novo_sistema():
    nome = request.form['nome']
    descricao = request.form['descricao']
    categoria = request.form['categoria']
    url = request.form['url']
    icone = request.form.get('icone', '')
    check_url = request.form.get('check_url', '')
    
    icone_upload = request.files.get('icone_upload')
    if icone_upload and icone_upload.filename:
        import os
        from werkzeug.utils import secure_filename
        filename = secure_filename(icone_upload.filename)
        upload_path = os.path.join(BASE_DIR, 'assets', filename)
        icone_upload.save(upload_path)
        icone = f'assets/{filename}'
    
    # Lógica simples para os Submenus baseada na entrada de texto
    opcoes_submenu = request.form.get('opcoes_submenu', '').strip()
    if not opcoes_submenu:
        opcoes_submenu = None

    conn = get_db_connection()
    conn.execute('''
        INSERT INTO sistemas_hub (nome, descricao, categoria, url, icone, check_url, opcoes_submenu)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (nome, descricao, categoria, url, icone, check_url, opcoes_submenu))
    conn.commit()
    conn.close()
    
    flash('Sistema adicionado com sucesso.', 'success')
    return redirect(request.referrer or url_for('hub_index'))

@app.route('/sistemas/deletar/<int:id>', methods=['POST'])
@login_required
def deletar_sistema(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM sistemas_hub WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Sistema removido.', 'success')
    return redirect(request.referrer or url_for('hub_index'))

@app.route('/sistemas/editar/<int:id>', methods=['POST'])
@login_required
def editar_sistema(id):
    nome = request.form['nome']
    descricao = request.form['descricao']
    categoria = request.form['categoria']
    url = request.form['url']
    icone = request.form.get('icone', '')
    check_url = request.form.get('check_url', '')
    
    icone_upload = request.files.get('icone_upload')
    if icone_upload and icone_upload.filename:
        import os
        from werkzeug.utils import secure_filename
        filename = secure_filename(icone_upload.filename)
        upload_path = os.path.join(BASE_DIR, 'assets', filename)
        icone_upload.save(upload_path)
        icone = f'assets/{filename}'
    
    opcoes_submenu = request.form.get('opcoes_submenu', '').strip()
    if not opcoes_submenu:
        opcoes_submenu = None

    conn = get_db_connection()
    conn.execute('''
        UPDATE sistemas_hub 
        SET nome=?, descricao=?, categoria=?, url=?, icone=?, check_url=?, opcoes_submenu=?
        WHERE id=?
    ''', (nome, descricao, categoria, url, icone, check_url, opcoes_submenu, id))
    conn.commit()
    conn.close()
    
    flash('Sistema atualizado com sucesso.', 'success')
    return redirect(request.referrer or url_for('hub_index'))

@app.route('/agentes')
def agentes_ia():
    with open(os.path.join(BASE_DIR, 'IA.html'), 'r', encoding='utf-8') as f:
        html = f.read()
    from flask import render_template_string
    return render_template_string(html)

@app.route('/index.css')
def hub_css():
    with open(os.path.join(BASE_DIR, 'index.css'), 'r', encoding='utf-8') as f:
        return f.read(), 200, {'Content-Type': 'text/css'}

@app.route('/index.js')
def hub_js():
    with open(os.path.join(BASE_DIR, 'index.js'), 'r', encoding='utf-8') as f:
        return f.read(), 200, {'Content-Type': 'application/javascript'}

from flask import send_from_directory
@app.route('/assets/<path:filename>')
def serve_assets(filename):
    return send_from_directory(os.path.join(BASE_DIR, 'assets'), filename)

@app.route('/ips')
@login_required
def ips_dashboard():
    conn = get_db_connection()
    
    # Metricas principais
    qtd_subredes = conn.execute('SELECT COUNT(*) FROM subredes').fetchone()[0]
    qtd_grupos = conn.execute('SELECT COUNT(*) FROM grupos').fetchone()[0]
    
    ips_ocupados = conn.execute('SELECT COUNT(*) FROM ips WHERE status = "Ocupado"').fetchone()[0]
    ips_livres = conn.execute('SELECT COUNT(*) FROM ips WHERE status = "Livre"').fetchone()[0]
    ips_reservados = conn.execute('SELECT COUNT(*) FROM ips WHERE status = "Reservado"').fetchone()[0]
    ips_dhcp = conn.execute('SELECT COUNT(*) FROM ips WHERE status = "DHCP"').fetchone()[0]
    
    total_ips = ips_ocupados + ips_livres + ips_reservados + ips_dhcp
    perc_utilizacao = round((ips_ocupados / total_ips * 100) if total_ips > 0 else 0, 1)
    
    # Visão geral das sub-redes
    subredes = conn.execute('SELECT * FROM subredes').fetchall()
    subredes_stats = []
    
    for sub in subredes:
        ocupados = conn.execute('SELECT COUNT(*) FROM ips WHERE subrede_id = ? AND status = "Ocupado"', (sub['id'],)).fetchone()[0]
        livres = conn.execute('SELECT COUNT(*) FROM ips WHERE subrede_id = ? AND status = "Livre"', (sub['id'],)).fetchone()[0]
        reservados = conn.execute('SELECT COUNT(*) FROM ips WHERE subrede_id = ? AND status = "Reservado"', (sub['id'],)).fetchone()[0]
        dhcp = conn.execute('SELECT COUNT(*) FROM ips WHERE subrede_id = ? AND status = "DHCP"', (sub['id'],)).fetchone()[0]
        total = ocupados + livres + reservados + dhcp
        perc = round((ocupados / total * 100) if total > 0 else 0, 1)
        subredes_stats.append({
            'info': sub,
            'ocupados': ocupados,
            'livres': livres,
            'reservados': reservados,
            'total': total,
            'perc': perc
        })
        
    # Atividade Recente
    atividades = conn.execute('SELECT * FROM atividades ORDER BY id DESC LIMIT 10').fetchall()
    
    conn.close()
    
    return render_template('index.html', 
                           qtd_subredes=qtd_subredes, 
                           qtd_grupos=qtd_grupos, 
                           ips_ocupados=ips_ocupados, 
                           ips_livres=ips_livres, 
                           perc_utilizacao=perc_utilizacao,
                           subredes_stats=subredes_stats,
                           atividades=atividades)

@app.route('/subredes', methods=['GET'])
@login_required
def subredes():
    conn = get_db_connection()
    subredes = conn.execute('SELECT * FROM subredes').fetchall()
    subredes_stats = []
    
    for sub in subredes:
        ocupados = conn.execute('SELECT COUNT(*) FROM ips WHERE subrede_id = ? AND status = "Ocupado"', (sub['id'],)).fetchone()[0]
        total = conn.execute('SELECT COUNT(*) FROM ips WHERE subrede_id = ?', (sub['id'],)).fetchone()[0]
        perc = round((ocupados / total * 100) if total > 0 else 0, 1)
        subredes_stats.append({
            'info': sub,
            'ocupados': ocupados,
            'total': total,
            'perc': perc
        })
        
    selected_id = request.args.get('id', type=int)
    selected_subrede = None
    ips = []
    grupos = conn.execute('SELECT * FROM grupos').fetchall()
    
    if selected_id:
        selected_subrede = conn.execute('SELECT * FROM subredes WHERE id = ?', (selected_id,)).fetchone()
        ips = conn.execute('''
            SELECT i.*, g.nome as grupo_nome, g.cor as grupo_cor 
            FROM ips i 
            LEFT JOIN grupos g ON i.grupo_id = g.id 
            WHERE i.subrede_id = ? 
            ORDER BY i.id ASC
        ''', (selected_id,)).fetchall()
        
    conn.close()
    return render_template('subredes.html', subredes_stats=subredes_stats, selected_subrede=selected_subrede, ips=ips, grupos=grupos)

@app.route('/subredes/nova', methods=['POST'])
@login_required
def nova_subrede():
    nome = request.form['nome']
    rede_cidr = request.form['rede_cidr']
    descricao = request.form.get('descricao', '')
    ip_inicial_dhcp = request.form.get('ip_inicial_dhcp', '')
    ip_final_dhcp = request.form.get('ip_final_dhcp', '')
    localizacao = request.form.get('localizacao', '')
    vlan_id = request.form.get('vlan_id', '')
    
    try:
        network = ipaddress.IPv4Network(rede_cidr, strict=False)
        hosts = list(network.hosts())
    except ValueError:
        flash('CIDR inválido. Use o formato 192.168.0.0/24', 'danger')
        return redirect(url_for('subredes'))
        
    conn = get_db_connection()
    try:
        cursor = conn.execute('''
            INSERT INTO subredes (nome, rede_cidr, descricao, ip_inicial_dhcp, ip_final_dhcp, localizacao, vlan_id) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (nome, rede_cidr, descricao, ip_inicial_dhcp, ip_final_dhcp, localizacao, vlan_id))
        subrede_id = cursor.lastrowid
        
        # Inserir IPs gerados
        for host in hosts:
            conn.execute('INSERT INTO ips (subrede_id, endereco_ip) VALUES (?, ?)', (subrede_id, str(host)))
            
        atualizar_ips_dhcp(conn, subrede_id, ip_inicial_dhcp, ip_final_dhcp)
        conn.commit()
        log_activity(f"Sub-rede {nome} ({rede_cidr}) criada", "", "Criacao")
        flash(f'Sub-rede criada com {len(hosts)} IPs.', 'success')
    except sqlite3.IntegrityError:
        flash('Esta sub-rede já existe.', 'danger')
    finally:
        conn.close()
        
    return redirect(url_for('subredes', id=subrede_id))

@app.route('/subredes/editar/<int:id>', methods=['POST'])
@login_required
def editar_subrede(id):
    nome = request.form['nome']
    rede_cidr = request.form['rede_cidr']
    descricao = request.form.get('descricao', '')
    ip_inicial_dhcp = request.form.get('ip_inicial_dhcp', '')
    ip_final_dhcp = request.form.get('ip_final_dhcp', '')
    localizacao = request.form.get('localizacao', '')
    vlan_id = request.form.get('vlan_id', '')
    
    conn = get_db_connection()
    conn.execute('''
        UPDATE subredes SET 
            nome = ?, rede_cidr = ?, descricao = ?, ip_inicial_dhcp = ?, 
            ip_final_dhcp = ?, localizacao = ?, vlan_id = ?
        WHERE id = ?
    ''', (nome, rede_cidr, descricao, ip_inicial_dhcp, ip_final_dhcp, localizacao, vlan_id, id))
    atualizar_ips_dhcp(conn, id, ip_inicial_dhcp, ip_final_dhcp)
    conn.commit()
    log_activity(f"Sub-rede {nome} ({rede_cidr}) atualizada", "", "Atualizacao")
    conn.close()
    
    flash('Sub-rede atualizada com sucesso.', 'success')
    return redirect(url_for('subredes', id=id))

@app.route('/subredes/deletar/<int:id>', methods=['POST'])
@login_required
def deletar_subrede(id):
    conn = get_db_connection()
    sub = conn.execute('SELECT nome, rede_cidr FROM subredes WHERE id = ?', (id,)).fetchone()
    if sub:
        conn.execute('DELETE FROM ips WHERE subrede_id = ?', (id,))
        conn.execute('DELETE FROM subredes WHERE id = ?', (id,))
        conn.commit()
        log_activity(f"Sub-rede {sub['nome']} ({sub['rede_cidr']}) deletada", "", "Delecao")
        flash('Sub-rede deletada.', 'success')
    conn.close()
    return redirect(url_for('subredes'))

@app.route('/ips/atualizar/<int:id>', methods=['POST'])
@login_required
def atualizar_ip(id):
    dispositivo = request.form.get('dispositivo', '')
    status = request.form['status']
    grupo_id = request.form.get('grupo_id')
    if not grupo_id: grupo_id = None
    
    endereco_mac = request.form.get('endereco_mac', '')
    observacoes = request.form.get('observacoes', '')
    
    data_atualizacao = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    conn = get_db_connection()
    ip_info = conn.execute('SELECT endereco_ip FROM ips WHERE id = ?', (id,)).fetchone()
    
    conn.execute('''
        UPDATE ips SET 
            dispositivo = ?, status = ?, grupo_id = ?, data_atualizacao = ?,
            endereco_mac = ?, observacoes = ?
        WHERE id = ?
    ''', (dispositivo, status, grupo_id, data_atualizacao, endereco_mac, observacoes, id))
    conn.commit()
    
    if ip_info:
        log_tipo = 'Ocupado' if status == 'Ocupado' else ('Livre' if status == 'Livre' else 'Reservado')
        log_activity(f"IP atualizado: {dispositivo or 'Desconhecido'}", ip_info['endereco_ip'], log_tipo)
        
    conn.close()
    
    subrede_id = request.form.get('subrede_id')
    flash('Dispositivo/IP atualizado.', 'success')
    return redirect(url_for('subredes', id=subrede_id, _anchor=f'ip-{id}'))

@app.route('/grupos', methods=['GET'])
@login_required
def grupos():
    conn = get_db_connection()
    grupos = conn.execute('SELECT * FROM grupos').fetchall()
    conn.close()
    return render_template('grupos.html', grupos=grupos)

@app.route('/grupos/novo', methods=['POST'])
@login_required
def novo_grupo():
    nome = request.form['nome']
    cor = request.form['cor']
    descricao = request.form.get('descricao', '')
    
    conn = get_db_connection()
    conn.execute('INSERT INTO grupos (nome, cor, descricao) VALUES (?, ?, ?)', (nome, cor, descricao))
    conn.commit()
    conn.close()
    
    flash('Grupo criado.', 'success')
    return redirect(url_for('grupos'))

@app.route('/grupos/deletar/<int:id>', methods=['POST'])
@login_required
def deletar_grupo(id):
    conn = get_db_connection()
    # Atualiza os IPs que usavam esse grupo para nulo
    conn.execute('UPDATE ips SET grupo_id = NULL WHERE grupo_id = ?', (id,))
    conn.execute('DELETE FROM grupos WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Grupo deletado.', 'success')
    return redirect(url_for('grupos'))


# ==========================================
# MÓDULO LINHAS TELEFÔNICAS (BLUEPRINT)
# ==========================================
import sys
sys.path.append(os.path.join(BASE_DIR, 'Linhas'))
from routes import linhas_bp
app.register_blueprint(linhas_bp, url_prefix='/linhas')

# ==========================================
# MÓDULO FERRAMENTAS (BLUEPRINT)
# ==========================================
import sys
sys.path.append(os.path.join(BASE_DIR, 'Ferramentas'))
from ferramentas_routes import ferramentas_bp
app.register_blueprint(ferramentas_bp, url_prefix='/ferramentas')

# ==========================================
# MÓDULO MONITORAMENTO (BLUEPRINT)
# ==========================================
sys.path.append(os.path.join(BASE_DIR, 'Monitoramento'))
from monitoramento_routes import monitoramento_bp
app.register_blueprint(monitoramento_bp, url_prefix='/monitoramento')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
