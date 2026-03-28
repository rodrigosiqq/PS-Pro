from flask import Flask
from .database import db
import os

def create_app():

    app = Flask(__name__)
    
    # Configuração do SQLite local
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///plantao.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Limite de 16MB
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True) # garantia de existência da pasta
    
    db.init_app(app)
    
    with app.app_context():
        # Importamos as rotas e modelos aqui dentro para evitar erros
        from . import routes, models

        app.register_blueprint(routes.bp)

        db.create_all() 
        
    return app