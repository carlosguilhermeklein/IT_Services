import os
import subprocess
import socket
import struct
import platform
from flask import Blueprint, render_template, request, jsonify, session, redirect

ferramentas_bp = Blueprint('ferramentas', __name__, template_folder='templates')

# Helper decorador temporário, pois o @login_required real está no app.py
from functools import wraps
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function

@ferramentas_bp.route('/')
@login_required
def index():
    return render_template('ferramentas.html')

@ferramentas_bp.route('/api/ping', methods=['POST'])
@login_required
def ping_host():
    data = request.get_json()
    host = data.get('host')
    if not host:
        return jsonify({'status': 'error', 'message': 'Host não informado.'}), 400
    
    # Previne injeção de comando simples (embora subprocess.run com shell=False já ajude)
    if ';' in host or '&' in host or '|' in host:
        return jsonify({'status': 'error', 'message': 'Host inválido.'}), 400

    param = '-n' if platform.system().lower() == 'windows' else '-c'
    command = ['ping', param, '4', host] # 4 pings para ter uma média

    try:
        output = subprocess.run(command, capture_output=True, text=True, timeout=10)
        return jsonify({
            'status': 'success' if output.returncode == 0 else 'error',
            'output': output.stdout,
            'host': host
        })
    except subprocess.TimeoutExpired:
        return jsonify({'status': 'error', 'message': 'Ping expirou (timeout).', 'host': host})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e), 'host': host})

@ferramentas_bp.route('/api/scanner', methods=['POST'])
@login_required
def scan_port():
    data = request.get_json()
    host = data.get('host')
    porta_str = data.get('porta')
    
    if not host or not porta_str:
        return jsonify({'status': 'error', 'message': 'Host ou porta não informados.'}), 400
    
    try:
        porta = int(porta_str)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2.0) # 2 segundos de timeout
        result = s.connect_ex((host, porta))
        s.close()
        
        if result == 0:
            return jsonify({'status': 'success', 'message': f'Porta {porta} está ABERTA em {host}.', 'open': True})
        else:
            return jsonify({'status': 'success', 'message': f'Porta {porta} está FECHADA em {host}.', 'open': False})
    except ValueError:
        return jsonify({'status': 'error', 'message': 'A porta deve ser um número inteiro.'}), 400
    except socket.gaierror:
        return jsonify({'status': 'error', 'message': 'Falha na resolução de nome (DNS).'}), 400
    except Exception as e:
         return jsonify({'status': 'error', 'message': str(e)}), 500

@ferramentas_bp.route('/api/wol', methods=['POST'])
@login_required
def wake_on_lan():
    data = request.get_json()
    mac_address = data.get('mac')
    if not mac_address:
        return jsonify({'status': 'error', 'message': 'Endereço MAC não informado.'}), 400
    
    # Formata o MAC
    mac_clean = mac_address.replace(':', '').replace('-', '').replace('.', '')
    if len(mac_clean) != 12:
        return jsonify({'status': 'error', 'message': 'Endereço MAC inválido. Formato esperado: AA:BB:CC:DD:EE:FF'}), 400
        
    try:
        # Constroi o pacote mágico: 6 vezes 0xFF + 16 vezes o MAC
        data_packet = bytes.fromhex('FF' * 6 + mac_clean * 16)
        
        # Envia via broadcast UDP
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.sendto(data_packet, ('255.255.255.255', 9))
        sock.close()
        
        return jsonify({'status': 'success', 'message': f'Pacote mágico enviado para {mac_address}'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500
