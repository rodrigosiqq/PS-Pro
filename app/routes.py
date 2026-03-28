import os
import json
import io
from functools import wraps
import jwt
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app, send_file, send_from_directory
from werkzeug.utils import secure_filename
from fpdf import FPDF
from .models import PassagemPlantao
from .database import db

bp = Blueprint('plantao', __name__, url_prefix='/api/plantao')

# Extensões permitidas
ALLOWED_EXTENSIONS = {'xls', 'xlsx', 'csv'}


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # O token geralmente vem no Header 'Authorization'
        if 'Authorization' in request.headers:
            # Padrão: "Bearer <token>"
            auth_header = request.headers['Authorization']
            token = auth_header.split(" ")[1] if " " in auth_header else auth_header

        if not token:
            return jsonify({'error': 'Token de acesso faltando!'}), 401

        try:
            # Decodifica o token usando a SECRET_KEY
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user_id = data['user_id']
        except Exception as e:
            return jsonify({'error': 'Token invalido ou expirado!'}), 401

        return f(current_user_id, *args, **kwargs)

    return decorated

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@bp.route('/registrar', methods=['POST'])
def registrar_plantao():
    data = request.form
    arquivo = request.files.get('relatorio')
    caminho_final = None

    if arquivo and allowed_file(arquivo.filename):
        filename = secure_filename(arquivo.filename)
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
        caminho_final = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        arquivo.save(caminho_final)

    try:
        # Nota: O checklist deve vir como string JSON do front
        checklist_data = data.get('checklist')
        if isinstance(checklist_data, str):
            checklist_data = json.loads(checklist_data)

        nova_passagem = PassagemPlantao(
            checklist_ferramentas=checklist_data,
            complicacoes=data.get('complicacoes'),
            os_pendente=data.get('os_pendente') == 'true',
            justificativa_os=data.get('justificativa_os'),
            gerou_ticket=data.get('gerou_ticket') == 'true',
            numero_ticket=data.get('numero_ticket'),
            tecnico_sainte_id=int(data.get('tecnico_sainte_id', 0)),
            tecnico_entrante_id=int(data.get('tecnico_entrante_id', 0)),
            anexo_relatorio_path=caminho_final
        )
        
        db.session.add(nova_passagem)
        db.session.commit()
        
        return jsonify({"message": "Plantão registrado!", "id": nova_passagem.id}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erro ao salvar: {str(e)}"}), 500

@bp.route('/historico', methods=['GET'])
def listar_historico():
    passagens = PassagemPlantao.query.order_by(PassagemPlantao.data_criacao.desc()).all()
    return jsonify([p.to_dict() for p in passagens]), 200

@bp.route('/relatorio-pdf/<int:id>', methods=['GET'])
def gerar_pdf_plantao(id):
    passagem = PassagemPlantao.query.get_or_404(id)
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", "B", 16)
    
    pdf.cell(190, 10, f"Relatorio de Passagem de Plantao #{passagem.id}", ln=True, align='C')
    pdf.ln(10)
    
    pdf.set_font("helvetica", size=12)
    pdf.cell(190, 10, f"Data: {passagem.data_criacao.strftime('%d/%m/%Y %H:%M')}", ln=True)
    pdf.cell(190, 10, f"Tecnico Sainte (ID): {passagem.tecnico_sainte_id}", ln=True)
    pdf.cell(190, 10, f"Tecnico Entrante (ID): {passagem.tecnico_entrante_id}", ln=True)
    pdf.ln(5)
    
    pdf.set_font("helvetica", "B", 12)
    pdf.cell(190, 10, "Checklist de Ferramentas:", ln=True)
    pdf.set_font("helvetica", size=11)
    
    items = passagem.checklist_ferramentas
    if isinstance(items, str):
        items = json.loads(items)
        
    for item, status in items.items():
        status_texto = "OK" if status else "PENDENTE"
        pdf.cell(190, 8, f"- {item.capitalize()}: {status_texto}", ln=True)
    
    pdf.ln(5)
    pdf.set_font("helvetica", "B", 12)
    pdf.cell(190, 10, "Status e Ocorrencias:", ln=True)
    pdf.set_font("helvetica", size=11)
    
    pdf.multi_cell(190, 8, f"Complicacoes: {passagem.complicacoes or 'Nenhuma'}")
    pdf.ln(2)
    
    pdf.cell(190, 8, f"OS Pendente: {'Sim' if passagem.os_pendente else 'Nao'}", ln=True)
    
    if passagem.os_pendente:
        pdf.multi_cell(190, 8, f"Justificativa: {passagem.justificativa_os or 'Sem justificativa'}")
        pdf.ln(2)

    status_ticket = f"Sim ({passagem.numero_ticket})" if passagem.gerou_ticket else "Nao gerado"
    pdf.cell(190, 8, f"Ticket: {status_ticket}", ln=True)

    # --- LINHA QUE ESTAVA FALTANDO ---
    pdf_output = pdf.output() 
    # ---------------------------------
    
    return send_file(
        io.BytesIO(pdf_output),
        mimetype='application/pdf',
        as_attachment=False,
        download_name=f"plantao_{passagem.id}.pdf"
    )

@bp.route('/download/<int:id>', methods=['GET'])
def baixar_relatorio(id):
    passagem = PassagemPlantao.query.get_or_404(id)
    if not passagem.anexo_relatorio_path:
        return jsonify({"error": "Sem anexo"}), 404
    return send_from_directory(os.path.dirname(passagem.anexo_relatorio_path), 
                               os.path.basename(passagem.anexo_relatorio_path), 
                               as_attachment=True)