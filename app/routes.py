import os
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from .models import PassagemPlantao
from .database import db

bp = Blueprint('plantao', __name__, url_prefix='/api/plantao')

# Extensões permitidas
ALLOWED_EXTENSIONS = {'xls', 'xlsx', 'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@bp.route('/registrar', methods=['POST'])
def registrar_plantao():
    # Agora pegamos os dados de 'form' em vez de 'get_json'
    # pois multipart/form-data envia campos assim
    data = request.form
    
    arquivo = request.files.get('relatorio')
    caminho_final = None

    # Lógica de Upload do Arquivo
    if arquivo and allowed_file(arquivo.filename):
        filename = secure_filename(arquivo.filename)
        # Adicionamos um timestamp para evitar nomes duplicados
        from datetime import datetime
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
        
        caminho_final = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        arquivo.save(caminho_final)

    try:
        # Nota: Como os dados vêm do form, números chegam como string. 
        # Precisamos converter se necessário.
        nova_passagem = PassagemPlantao(
            checklist_ferramentas=data.get('checklist'), # O React deve enviar como string JSON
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
        
        return jsonify({"message": "Plantão e arquivo salvos!", "id": nova_passagem.id}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erro ao salvar: {str(e)}"}), 500
    

import os
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from .models import PassagemPlantao
from .database import db

bp = Blueprint('plantao', __name__, url_prefix='/api/plantao')

# Extensões permitidas
ALLOWED_EXTENSIONS = {'xls', 'xlsx', 'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@bp.route('/registrar', methods=['POST'])
def registrar_plantao():
    # Agora pegamos os dados de 'form' em vez de 'get_json'
    # pois multipart/form-data envia campos assim
    data = request.form
    
    arquivo = request.files.get('relatorio')
    caminho_final = None

    # Lógica de Upload do Arquivo
    if arquivo and allowed_file(arquivo.filename):
        filename = secure_filename(arquivo.filename)
        # Adicionamos um timestamp para evitar nomes duplicados
        from datetime import datetime
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
        
        caminho_final = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        arquivo.save(caminho_final)

    try:
        # Nota: Como os dados vêm do form, números chegam como string. 
        # Precisamos converter se necessário.
        nova_passagem = PassagemPlantao(
            checklist_ferramentas=data.get('checklist'), # O React deve enviar como string JSON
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
        
        return jsonify({"message": "Plantão e arquivo salvos!", "id": nova_passagem.id}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erro ao salvar: {str(e)}"}), 500