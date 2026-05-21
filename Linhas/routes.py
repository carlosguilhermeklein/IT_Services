import sqlite3
import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session

linhas_bp = Blueprint('linhas', __name__, template_folder='templates')

LINHAS_DB_FILE = os.path.join(os.path.dirname(__file__), 'linhas.db')

def get_linhas_db_connection():
    conn = sqlite3.connect(LINHAS_DB_FILE)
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

@linhas_bp.route('/dashboard')
@login_required
def linhas_dashboard():
    conn = get_linhas_db_connection()
    total_linhas = conn.execute('SELECT COUNT(*) FROM linhas_moveis').fetchone()[0]
    linhas_ativas = conn.execute('SELECT COUNT(*) FROM linhas_moveis WHERE status = "Ativo"').fetchone()[0]
    gasto_total = conn.execute('SELECT SUM(valor_mensal) FROM linhas_moveis WHERE status = "Ativo"').fetchone()[0] or 0.0
    
    # Agrupamentos para gráficos (convertidos para dict para tojson funcionar)
    custo_por_centro = [dict(row) for row in conn.execute('SELECT centro_custo, SUM(valor_mensal) as total, COUNT(*) as qtd FROM linhas_moveis WHERE status = "Ativo" GROUP BY centro_custo ORDER BY total DESC').fetchall()]
    
    centros_qtd = len(custo_por_centro)
    maior_centro = custo_por_centro[0] if custo_por_centro else None
    
    status_dist = [dict(row) for row in conn.execute('SELECT status, COUNT(*) as qtd FROM linhas_moveis GROUP BY status').fetchall()]
    operadora_dist = [dict(row) for row in conn.execute('SELECT operadora, SUM(valor_mensal) as total FROM linhas_moveis WHERE status="Ativo" GROUP BY operadora').fetchall()]
    
    conn.close()
    
    return render_template('linhas_dashboard.html', 
                           total_linhas=total_linhas,
                           linhas_ativas=linhas_ativas,
                           gasto_total=gasto_total,
                           centros_qtd=centros_qtd,
                           maior_centro=maior_centro,
                           custo_por_centro=custo_por_centro,
                           status_dist=status_dist,
                           operadora_dist=operadora_dist)

@linhas_bp.route('/gestao')
@login_required
def linhas_gestao():
    conn = get_linhas_db_connection()
    linhas = conn.execute('SELECT * FROM linhas_moveis ORDER BY centro_custo, numero').fetchall()
    conn.close()
    return render_template('linhas_gestao.html', linhas=linhas)

@linhas_bp.route('/auditoria')
@login_required
def linhas_auditoria():
    conn = get_linhas_db_connection()
    linhas = conn.execute('SELECT * FROM linhas_moveis ORDER BY status_auditoria, numero').fetchall()
    conn.close()
    
    pendentes = sum(1 for l in linhas if l['status_auditoria'] == 'Pendente')
    ok = sum(1 for l in linhas if l['status_auditoria'] == 'OK')
    alterados = sum(1 for l in linhas if l['status_auditoria'] == 'Alterado')
    excluir = sum(1 for l in linhas if l['status_auditoria'] == 'Excluir')
    
    return render_template('linhas_auditoria.html', linhas=linhas, pendentes=pendentes, ok=ok, alterados=alterados, excluir=excluir)

@linhas_bp.route('/nova', methods=['POST'])
@login_required
def nova_linha():
    numero = request.form['numero']
    valor_mensal = request.form['valor_mensal']
    responsavel = request.form['responsavel']
    centro_custo = request.form['centro_custo']
    operadora = request.form['operadora']
    
    conn = get_linhas_db_connection()
    conn.execute('''
        INSERT INTO linhas_moveis (numero, valor_mensal, responsavel, centro_custo, operadora, ultima_edicao)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (numero, valor_mensal, responsavel, centro_custo, operadora, session.get('username', 'Admin')))
    conn.commit()
    conn.close()
    
    flash('Linha adicionada com sucesso.', 'success')
    return redirect(url_for('linhas.linhas_gestao'))

@linhas_bp.route('/deletar/<int:id>', methods=['POST'])
@login_required
def deletar_linha(id):
    conn = get_linhas_db_connection()
    conn.execute('DELETE FROM linhas_moveis WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Linha removida.', 'success')
    return redirect(request.referrer or url_for('linhas.linhas_gestao'))

@linhas_bp.route('/auditoria/atualizar/<int:id>', methods=['POST'])
@login_required
def auditar_linha(id):
    status_auditoria = request.form['status_auditoria']
    
    conn = get_linhas_db_connection()
    conn.execute('UPDATE linhas_moveis SET status_auditoria = ?, ultima_edicao = ? WHERE id = ?', (status_auditoria, session.get('username', 'Admin'), id))
    conn.commit()
    conn.close()
    
    flash('Auditoria registrada.', 'success')
    return redirect(url_for('linhas.linhas_auditoria'))
