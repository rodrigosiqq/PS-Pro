import os
import json
import jwt
import io
from functools import wraps
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app, send_from_directory, make_response
from werkzeug.utils import secure_filename 
from fpdf import FPDF
from .models import PassagemPlantao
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
        nova_passagem = PassagemPlantao(
            checklist_ferramentas=json.loads(data.get('ferramentas', '[]')),
            # Capturando os novos campos do Passo 3 do Dashboard
            complicacoes=data.get('complicacoes'), 
            ocorrencias=data.get('ocorrencias'), # Relato Geral
            numero_ticket=data.get('numero_ticket'),
            gerou_ticket=data.get('gerou_ticket') == 'true',
            tecnico_sainte_id=current_user_id,
            tecnico_entrante_id=0, # Futura integração com Auth
            anexo_relatorio_path=caminho_final
        )
        
        db.session.add(nova_passagem)
        db.session.commit()
        return jsonify({"message": "Plantão registrado com sucesso!", "id": nova_passagem.id}), 201
    except Exception as e:
        db.session.rollback()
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
            "tecnico_entrante": f"Técnico ID {p.tecnico_sainte_id}", 
            "lider_turno": "Turno Atual",
            "data_plantao": p.data_criacao.strftime('%d/%m/%Y'),
            "horario_inicio": p.data_criacao.strftime('%H:%M'),
            "ocorrencias": p.ocorrencias,
            "complicacoes": p.complicacoes,
            "numero_ticket": p.numero_ticket,
            "ferramentas": p.checklist_ferramentas
        } for p in passagens])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/gerar_pdf/<int:id>', methods=['GET'])
@token_required
def gerar_pdf(current_user_id, id):
    p = PassagemPlantao.query.get_or_404(id)
    
    try:
        pdf = FPDF()
        pdf.add_page()
        
        # Título
        pdf.set_font("Arial", "B", 16)
        pdf.cell(190, 10, "RELATORIO DE PASSAGEM DE PLANTAO", ln=True, align='C')
        pdf.ln(10)
        
        # Informações
        pdf.set_font("Arial", "B", 11)
        pdf.cell(95, 10, f"Data: {p.data_criacao.strftime('%d/%m/%Y')}")
        pdf.cell(95, 10, f"Ticket: {p.numero_ticket or 'N/A'}", ln=True)
        pdf.ln(5)
        
        # Seções de texto (Relatório e Complicações)
        pdf.set_fill_color(230, 230, 230)
        pdf.cell(190, 10, "1. RELATORIO DE ATIVIDADES", ln=True, fill=True)
        pdf.set_font("Arial", "", 10)
        pdf.multi_cell(190, 7, str(p.ocorrencias or "Sem registros."))
        pdf.ln(5)
        
        pdf.set_font("Arial", "B", 11)
        pdf.cell(190, 10, "2. COMPLICACOES TECNICAS", ln=True, fill=True)
        pdf.set_font("Arial", "", 10)
        pdf.multi_cell(190, 7, str(p.complicacoes or "Nenhuma."))

        # Gerar os bytes do PDF
        # dest='S' retorna uma string/bytes dependendo da versão
        pdf_content = pdf.output(dest='S')
        
        # Se for string (versões antigas do fpdf), converte para bytes
        if isinstance(pdf_content, str):
            pdf_content = pdf_content.encode('latin-1')

        response = make_response(pdf_content)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'inline; filename=plantao_{id}.pdf'
        return response

    except Exception as e:
        print(f"Erro ao gerar PDF: {str(e)}")
        return jsonify({"error": "Erro interno ao gerar o documento"}), 500

@bp.route('/download/<int:plantao_id>', methods=['GET'])
@token_required
def baixar_planilha(current_user_id, plantao_id):
    plantao = PassagemPlantao.query.get_or_404(plantao_id)
    if not plantao.anexo_relatorio_path:
        return jsonify({"error": "Arquivo não encontrado"}), 404

    directory = os.path.dirname(plantao.anexo_relatorio_path)
    filename = os.path.basename(plantao.anexo_relatorio_path)
    return send_from_directory(directory, filename, as_attachment=True)