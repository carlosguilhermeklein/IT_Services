import re

with open(r'c:\Serviços TI\Ips\app.py', 'r', encoding='utf-8') as f:
    code = f.read()

# Add imports
imports = """import sqlite3
import os
import ipaddress
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash"""

code = re.sub(r'import sqlite3.*?from flask import Flask.*?\n', imports + '\n', code, flags=re.DOTALL)

# Add session config
config = """
app = Flask(__name__, static_folder='.', static_url_path='', template_folder='templates')
app.secret_key = 'ip_manager_secret_key'
app.permanent_session_lifetime = timedelta(days=30)
"""
code = re.sub(r"app = Flask.*?app\.secret_key = 'ip_manager_secret_key'\n", config, code, flags=re.DOTALL)

# Add login decorator and auth routes right before @app.route('/')
auth_logic = """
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
    return redirect(url_for('usuarios'))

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
    return redirect(url_for('usuarios'))

"""
code = code.replace("@app.route('/')", auth_logic + "@app.route('/')\n@login_required")

# Add @login_required to other major routes
routes_to_protect = [
    "@app.route('/ips')",
    "@app.route('/subredes', methods=['GET'])",
    "@app.route('/subredes/nova', methods=['POST'])",
    "@app.route('/subredes/editar/<int:id>', methods=['POST'])",
    "@app.route('/subredes/deletar/<int:id>', methods=['POST'])",
    "@app.route('/ips/atualizar/<int:id>', methods=['POST'])",
    "@app.route('/grupos', methods=['GET'])",
    "@app.route('/grupos/novo', methods=['POST'])",
    "@app.route('/grupos/deletar/<int:id>', methods=['POST'])"
]

for r in routes_to_protect:
    code = code.replace(r, r + "\n@login_required")

with open(r'c:\Serviços TI\Ips\app.py', 'w', encoding='utf-8') as f:
    f.write(code)

print("Authentication added successfully to app.py")
