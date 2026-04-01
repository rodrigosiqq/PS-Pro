import os
import json
import jwt
from functools import wraps
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from werkzeug.utils import secure_filename 
from .models import PassagemPlantao # Removido o 'User' daqui
from .database import db

bp = Blueprint('plantao', __name__, url_prefix='/api/plantao')

# --- 1. DECORADOR DE AUTENTICAÇÃO ---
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
            # Apenas decodificamos o ID do token para validar o acesso
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user_id = data['user_id']
        except Exception:
            return jsonify({'error': 'Token invalido!'}), 401

        return f(current_user_id, *args, **kwargs)
    return decorated

# --- 2. UTILITÁRIOS ---
ALLOWED_EXTENSIONS = {'xls', 'xlsx', 'csv'}
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- 3. ROTAS ---

@bp.route('/registrar', methods=['POST'])
@token_required
def registrar_plantao(current_user_id):
    data = request.form
    arquivo = request.files.get('planilha')
    caminho_final = None

    if arquivo and allowed_file(arquivo.filename):
        filename = secure_filename(arquivo.filename)
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
        caminho_final = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        arquivo.save(caminho_final)

    try:
        # Pegamos os nomes que o Dashboard (React) está enviando no FormData
        # tecnicoEntrante e liderTurno devem coincidir com os nomes no seu Dashboard.tsx
        nova_passagem = PassagemPlantao(
            checklist_ferramentas=json.loads(data.get('ferramentas', '[]')),
            complicacoes=data.get('complicacoes'), 
            ocorrencias=data.get('ocorrencias'), 
            numero_ticket=data.get('numero_ticket'),
            gerou_ticket=data.get('gerou_ticket') == 'true',
            
            # Salvando os nomes textuais no banco do Plantão
            tecnico_entrante=data.get('tecnicoEntrante', 'Não informado'),
            lider_turno=data.get('liderTurno', 'Não informado'),
            
            tecnico_sainte_id=current_user_id,
            anexo_relatorio_path=caminho_final
        )
        
        db.session.add(nova_passagem)
        db.session.commit()
        return jsonify({"message": "Plantão registrado com sucesso!", "id": nova_passagem.id}), 201
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao salvar no banco: {e}") # Log para ajudar no terminal
        return jsonify({"error": str(e)}), 500

@bp.route('/historico', methods=['GET'])
@token_required
def obter_historico(current_user_id):
    data_query = request.args.get('data')
    if not data_query:
        return jsonify([])

    try:
        passagens = PassagemPlantao.query.filter(
            db.func.date(PassagemPlantao.data_criacao) == data_query
        ).all()

        return jsonify([{
            "id": p.id,
            "tecnico_entrante": p.tecnico_entrante, 
            "lider_turno": p.lider_turno,
            "data_plantao": p.data_criacao.strftime('%d/%m/%Y'),
            "horario_inicio": p.data_criacao.strftime('%H:%M'),
            "ocorrencias": p.ocorrencias,
            "complicacoes": p.complicacoes,
            "numero_ticket": p.numero_ticket,
            "ferramentas": p.checklist_ferramentas
        } for p in passagens])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/detalhes/<int:id>', methods=['GET'])
@token_required
def obter_detalhes_plantao(current_user_id, id):
    p = PassagemPlantao.query.get_or_404(id)
    return jsonify({
        "id": p.id,
        "tecnico_entrante": p.tecnico_entrante,
        "lider_turno": p.lider_turno,
        "data_plantao": p.data_criacao.strftime('%d/%m/%Y'),
        "horario_inicio": p.data_criacao.strftime('%H:%M'),
        "ocorrencias": p.ocorrencias,
        "complicacoes": p.complicacoes,
        "numero_ticket": p.numero_ticket,
        "ferramentas": p.checklist_ferramentas
    })

@bp.route('/download/<int:plantao_id>', methods=['GET'])
@token_required
def baixar_planilha(current_user_id, plantao_id):
    plantao = PassagemPlantao.query.get_or_404(plantao_id)
    if not plantao.anexo_relatorio_path:
        return jsonify({"error": "Arquivo não encontrado"}), 404

    directory = os.path.dirname(plantao.anexo_relatorio_path)
    filename = os.path.basename(plantao.anexo_relatorio_path)
    return