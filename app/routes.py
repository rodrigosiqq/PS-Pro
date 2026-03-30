import os
import json
import io
import jwt
from functools import wraps
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app, send_file, send_from_directory
from werkzeug.utils import secure_filename 
from fpdf import FPDF
from .models import PassagemPlantao
from .database import db


bp = Blueprint('plantao', __name__, url_prefix='/api/plantao')

# --- 1. DEFINIÇÃO DO DECORADOR (DEVE FICAR AQUI) ---
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            token = auth_header.split(" ")[1] if " " in auth_header else auth_header

        if not token:
            return jsonify({'error': 'Token faltando!'}), 401

        try:
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user_id = data['user_id']
        except Exception:
            return jsonify({'error': 'Token invalido!'}), 401

        return f(current_user_id, *args, **kwargs)
    return decorated

# --- 2. DEFINIÇÃO DA FUNÇÃO ALLOWED_FILE (DEVE FICAR AQUI) ---
ALLOWED_EXTENSIONS = {'xls', 'xlsx', 'csv'}
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- 3. AGORA SIM AS ROTAS ---
@bp.route('/registrar', methods=['POST'])
@token_required
def registrar_plantao(current_user_id):
    # 'data' contém os campos de texto do formulário
    data = request.form
    
    # 'arquivo' contém o arquivo XLS/XLSX
    arquivo = request.files.get('relatorio')
    caminho_final = None

    # 1. Lógica de Upload (se houver arquivo)
    if arquivo and allowed_file(arquivo.filename):
        filename = secure_filename(arquivo.filename)
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
        caminho_final = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        arquivo.save(caminho_final)

    try:
        # 2. Tratamento do Checklist (converte string JSON do front para objeto Python)
        checklist_raw = data.get('checklist', '{}')
        checklist_data = json.loads(checklist_raw) if isinstance(checklist_raw, str) else checklist_raw

        # 3. Criação do objeto no Banco de Dados
        nova_passagem = PassagemPlantao(
            checklist_ferramentas=checklist_data,
            complicacoes=data.get('complicacoes'),
            os_pendente=data.get('os_pendente') == 'true',
            justificativa_os=data.get('justificativa_os'),
            gerou_ticket=data.get('gerou_ticket') == 'true',
            numero_ticket=data.get('numero_ticket'),
            
            # AQUI ESTÁ A MÁGICA:
            # O ID do técnico sainte vem do TOKEN (segurança)
            # O ID do técnico entrante vem do FORM (quem está recebendo)
            tecnico_sainte_id=current_user_id, 
            tecnico_entrante_id=int(data.get('tecnico_entrante_id', 0)),
            
            anexo_relatorio_path=caminho_final
        )
        
        db.session.add(nova_passagem)
        db.session.commit()
        
        return jsonify({
            "message": "Plantao registrado com sucesso!", 
            "id": nova_passagem.id,
            "tecnico_id": current_user_id
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erro ao salvar no banco: {str(e)}"}), 500