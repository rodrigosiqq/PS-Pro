from .database import db
from datetime import datetime

class PassagemPlantao(db.Model):
    __tablename__ = 'passagens_plantao'
    
    id = db.Column(db.Integer, primary_key=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Checklist e Complicacoes
    checklist_ferramentas = db.Column(db.JSON, nullable=False) # Armazena como lista/dict
    complicacoes = db.Column(db.Text)
    
    # OS e Tickets
    os_pendente = db.Column(db.Boolean, default=False)
    justificativa_os = db.Column(db.Text)
    gerou_ticket = db.Column(db.Boolean, default=False)
    numero_ticket = db.Column(db.String(50))
    
    # Assinaturas (IDs que virão do seu futuro Auth Service)
    tecnico_id = db.Column(db.Integer, nullable=False)
    confirmacao_tecnico_id = db.Column(db.Integer, nullable=False)
    
    # Relatório XLS (Caminho do arquivo)
    anexo_xls_path = db.Column(db.String(255))

    def __repr__(self):
        return f'<Passagem {self.id} - Técnico {self.tecnico_id}>'