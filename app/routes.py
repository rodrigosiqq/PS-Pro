from flask import Blueprint, request, jsonify
from .models import PassagemPlantao
from .database import db

# Criamos um Blueprint para organizar as rotas do plantão
bp = Blueprint('plantao', __name__, url_prefix='/api/plantao')

@bp.route('/registrar', methods=['POST'])
def registrar_plantao():
    data = request.get_json()
    
    try:
        nova_passagem = PassagemPlantao(
            checklist_ferramentas=data.get('checklist'),
            complicacoes=data.get('complicacoes'),
            os_pendente=data.get('os_pendente', False),
            justificativa_os=data.get('justificativa_os'),
            gerou_ticket=data.get('gerou_ticket', False),
            numero_ticket=data.get('numero_ticket'),
            tecnico_id=data.get('tecnico_id'),
            confirmacao_tecnico_id=data.get('confirmacao_id'),
            anexo_xls_path=data.get('anexo_path')
        )
        
        db.session.add(nova_passagem)
        db.session.commit()
        
        return jsonify({"message": "Plantão registrado com sucesso!", "id": nova_passagem.id}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400

@bp.route('/historico', methods=['GET'])
def listar_historico():
    passagens = PassagemPlantao.query.order_by(PassagemPlantao.data_criacao.desc()).all()
    resultado = []
    for p in passagens:
        resultado.append({
            "id": p.id,
            "data": p.data_criacao.strftime('%d/%m/%Y %H:%M'),
            "tecnico": p.tecnico_id,
            "ticket": p.numero_ticket if p.gerou_ticket else "N/A"
        })
    return jsonify(resultado), 200