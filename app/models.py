from .database import db
from datetime import datetime

class PassagemPlantao(db.Model):
    __tablename__ = 'passagens_plantao'
    
    id = db.Column(db.Integer, primary_key=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)


    
    # --- Checklist e Ocorrências ---
    # Armazena um dicionário/lista de ferramentas e seu estado (ex: {"chave_fenda": True})
    checklist_ferramentas = db.Column(db.JSON, nullable=False)
    complicacoes = db.Column(db.Text, nullable=True)
    ocorrencias = db.Column(db.Text, nullable=True)
    
    # --- Ordem de Serviço (OS) ---
    os_pendente = db.Column(db.Boolean, default=False)
    justificativa_os = db.Column(db.Text, nullable=True)
    
    # --- Tickets ---
    gerou_ticket = db.Column(db.Boolean, default=False)
    numero_ticket = db.Column(db.String(50), nullable=True)
    
 # --- Assinaturas e Informações de Texto ---
    tecnico_entrante = db.Column(db.String(100), nullable=True) # Nome vindo do Select
    lider_turno = db.Column(db.String(100), nullable=True)      # Nome vindo do Token
    tecnico_sainte_id = db.Column(db.Integer, nullable=False)   # Mantemos este para rastro do ID
    
    # --- Arquivos ---
    # Caminho do arquivo XLS no servidor
    anexo_relatorio_path = db.Column(db.String(255), nullable=True)

    def to_dict(self):
        """Método auxiliar para converter o objeto em dicionário (JSON)"""
        return {
            "id": self.id,
            "data": self.data_criacao.isoformat(),
            "checklist": self.checklist_ferramentas,
            "complicacoes": self.complicacoes,
            "os_pendente": self.os_pendente,
            "justificativa_os": self.justificativa_os,
            "gerou_ticket": self.gerou_ticket,
            "numero_ticket": self.numero_ticket,
            "tecnico_sainte": self.tecnico_sainte_id,
            "tecnico_entrante": self.tecnico_entrante_id,
            "anexo": self.anexo_relatorio_path
        }

    def __repr__(self):
        return f'<Passagem {self.id} - Ticket {self.numero_ticket}>'