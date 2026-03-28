from flask import Blueprint, request, jsonify
from .models import PassagemPlantao
from .database import db

# Criamos o Blueprint para organizar as rotas do serviço de plantão
bp = Blueprint('plantao', __name__, url_prefix='/api/plantao')

@bp.route('/registrar', methods=['POST'])
def registrar_plantao():
    data = request.get_json()
    
    # Validação básica de campos obrigatórios
    if not data or 'checklist' not in data or 'tecnico_sainte_id' not in data:
        return jsonify({"error": "Dados incompletos. Checklist e ID do técnico são obrigatórios."}), 400

    try:
        nova_passagem = PassagemPlantao(
            checklist_ferramentas=data.get('checklist'),
            complicacoes=data.get('complicacoes'),
            os_pendente=data.get('os_pendente', False),
            justificativa_os=data.get('justificativa_os'),
            gerou_ticket=data.get('gerou_ticket', False),
            numero_ticket=data.get('numero_ticket'),
            tecnico_sainte_id=data.get('tecnico_sainte_id'),
            tecnico_entrante_id=data.get('tecnico_entrante_id'),
            anexo_relatorio_path=data.get('anexo_path')
        )
        
        db.session.add(nova_passagem)
        db.session.commit()
        
        return jsonify({
            "message": "Plantão registrado com sucesso!",
            "id": nova_passagem.id
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erro ao salvar: {str(e)}"}), 500

@bp.route('/historico', methods=['GET'])
def listar_historico():
    # Busca todos os registros ordenados pelo mais recente
    passagens = PassagemPlantao.query.order_by(PassagemPlantao.data_criacao.desc()).all()
    
    # Usa o método to_dict() que criamos no models.py
    return jsonify([p.to_dict() for p in passagens]), 200

@bp.route('/detalhes/<int:id>', methods=['GET'])
def obter_detalhes(id):
    passagem = PassagemPlantao.query.get_or_404(id)
    return jsonify(passagem.to_dict()), 200