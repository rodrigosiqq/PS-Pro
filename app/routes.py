import os
import json
import io
import jwt
from functools import wraps
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app, send_file, send_from_directory, make_response
from werkzeug.utils import secure_filename 
from flask import send_from_directory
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


@bp.route('/download/<int:plantao_id>', methods=['GET'])
@token_required
def baixar_planilha(current_user_id, plantao_id):
    plantao = PassagemPlantao.query.get_or_404(plantao_id)
    
    if not plantao.anexo_relatorio_path:
        return jsonify({"error": "Nenhum arquivo anexo encontrado"}), 404

    # Extrai o diretório e o nome do arquivo do caminho salvo
    directory = os.path.dirname(plantao.anexo_relatorio_path)
    filename = os.path.basename(plantao.anexo_relatorio_path)

    return send_from_directory(directory, filename, as_attachment=True)

# --- 2. DEFINIÇÃO DA FUNÇÃO ALLOWED_FILE (DEVE FICAR AQUI) ---
ALLOWED_EXTENSIONS = {'xls', 'xlsx', 'csv'}
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ... (mantenha os imports e o decorador token_required)

@bp.route('/registrar', methods=['POST'])
@token_required
def registrar_plantao(current_user_id):
    data = request.form
    arquivo = request.files.get('planilha') # O front envia como 'planilha'
    caminho_final = None

    if arquivo and allowed_file(arquivo.filename):
        filename = secure_filename(arquivo.filename)
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
        caminho_final = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        arquivo.save(caminho_final)

    try:
        # Mapeando o que vem do seu Dashboard.tsx para o Banco
        nova_passagem = PassagemPlantao(
            # O front envia 'ferramentas' como lista JSON
            checklist_ferramentas=json.loads(data.get('ferramentas', '[]')),
            # O front envia 'ocorrencias'
            complicacoes=data.get('ocorrencias'),
            # IDs de técnicos (Como ainda não temos o ID real do entrante, salvamos 0 ou o nome)
            tecnico_sainte_id=current_user_id,
            tecnico_entrante_id=0, # Ajustaremos quando tivermos a lista de usuários
            anexo_relatorio_path=caminho_final
        )
        
        db.session.add(nova_passagem)
        db.session.commit()
        return jsonify({"message": "Sucesso!"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# Rota gerar pdf ****

@bp.route('/gerar_pdf/<int:id>', methods=['GET'])
@token_required
def gerar_pdf(current_user_id, id):
    p = PassagemPlantao.query.get_or_404(id)
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    
    # Cabeçalho
    pdf.cell(190, 10, "RELATÓRIO DE PASSAGEM DE PLANTÃO", ln=True, align='C')
    pdf.ln(10)
    
    # Info Básica
    pdf.set_font("Arial", "B", 12)
    pdf.cell(95, 10, f"Data: {p.data_criacao.strftime('%d/%m/%Y')}")
    pdf.cell(95, 10, f"ID Registro: #{p.id}", ln=True)
    pdf.ln(5)
    
    # Seção de Ocorrências
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(190, 10, "RELATO DE OCORRÊNCIAS", ln=True, fill=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(190, 8, str(p.complicacoes))
    pdf.ln(10)
    
    # Seção de Ferramental
    pdf.set_font("Arial", "B", 12)
    pdf.cell(190, 10, "CHECKLIST DE FERRAMENTAL", ln=True, fill=True)
    pdf.set_font("Arial", "", 11)
    ferramentas_str = ", ".join(p.checklist_ferramentas) if p.checklist_ferramentas else "Nenhuma"
    pdf.multi_cell(190, 8, ferramentas_str)

    # Retorna o PDF para o navegador
    response = make_response(pdf.output())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=plantao_{id}.pdf'
    return response


# --- NOVA ROTA DE HISTÓRICO ---
@bp.route('/historico', methods=['GET'])
@token_required
def obter_historico(current_user_id):
    data_query = request.args.get('data') # Ex: 2026-04-01
    if not data_query:
        return jsonify([])

    try:
        # Filtra no banco pela data (ignorando a hora)
        passagens = PassagemPlantao.query.filter(
            db.func.date(PassagemPlantao.data_criacao) == data_query
        ).all()

        # O React espera nomes específicos, vamos converter aqui:
        return jsonify([{
            "id": p.id,
            "tecnico_entrante": "Técnico Gemini", # Provisório até ligar o Auth
            "lider_turno": "Líder Rodrigo",      # Provisório
            "data_plantao": p.data_criacao.strftime('%d/%m/%Y'),
            "horario_inicio": p.data_criacao.strftime('%H:%M'),
            "ocorrencias": p.complicacoes,
            "ferramentas": p.checklist_ferramentas
        } for p in passagens])
    except Exception as e:
        return jsonify({"error": str(e)}), 500