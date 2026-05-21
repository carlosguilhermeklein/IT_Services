import os
import sqlite3
import subprocess
import socket
import platform
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session

monitoramento_bp = Blueprint('monitoramento', __name__, template_folder='templates')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_FILE = os.path.join(BASE_DIR, 'Ips', 'ip_manager.db')

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# Helper decorador temporário, pois o @login_required real está no app.py
from functools import wraps
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function

@monitoramento_bp.route('/')
@login_required
def dashboard():
    conn = get_db_connection()
    servicos = conn.execute('SELECT * FROM servicos_monitorados ORDER BY nome').fetchall()
    conn.close()
    return render_template('monitoramento.html', servicos=servicos)

@monitoramento_bp.route('/novo', methods=['POST'])
@login_required
def novo_servico():
    nome = request.form['nome']
    endereco = request.form['endereco']
    tipo = request.form['tipo']
    porta = request.form.get('porta')
    
    if not porta:
        porta = None
        
    conn = get_db_connection()
    conn.execute('INSERT INTO servicos_monitorados (nome, endereco, tipo, porta) VALUES (?, ?, ?, ?)', 
                 (nome, endereco, tipo, porta))
    conn.commit()
    conn.close()
    
    flash('Serviço adicionado ao monitoramento.', 'success')
    return redirect(url_for('monitoramento.dashboard'))

@monitoramento_bp.route('/deletar/<int:id>', methods=['POST'])
@login_required
def deletar_servico(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM servicos_monitorados WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Serviço removido.', 'success')
    return redirect(url_for('monitoramento.dashboard'))

@monitoramento_bp.route('/api/check/<int:id>', methods=['POST'])
@login_required
def check_servico(id):
    conn = get_db_connection()
    servico = conn.execute('SELECT * FROM servicos_monitorados WHERE id = ?', (id,)).fetchone()
    
    if not servico:
        conn.close()
        return jsonify({'status': 'error', 'message': 'Serviço não encontrado'})
        
    endereco = servico['endereco']
    tipo = servico['tipo']
    porta = servico['porta']
    
    is_online = False
    
    if tipo == 'ping':
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        command = ['ping', param, '1', endereco]
        try:
            # shell=False to prevent injection, capture output to hide from console
            output = subprocess.run(command, capture_output=True, text=True, timeout=5)
            is_online = (output.returncode == 0)
        except:
            is_online = False
            
    elif tipo == 'porta' and porta:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(2.0)
            result = s.connect_ex((endereco, int(porta)))
            s.close()
            is_online = (result == 0)
        except:
            is_online = False
            
    novo_status = 'Online' if is_online else 'Offline'
    agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    conn.execute('UPDATE servicos_monitorados SET status_atual = ?, ultima_verificacao = ? WHERE id = ?', 
                 (novo_status, agora, id))
    conn.commit()
    conn.close()
    
    return jsonify({
        'status': 'success', 
        'id': id, 
        'estado_atual': novo_status, 
        'ultima_verificacao': agora
    })
