from flask import Flask
from .database import db
from dotenv import load_dotenv
import os
from flask_cors import CORS

load_dotenv()
def create_app():

    app = Flask(__name__)

    # 2. Configuração do CORS
    # Permitimos especificamente o header Authorization para o JWT
    CORS(app, resources={r"/api/*": {
        "origins": "http://localhost:5173",
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }})
    
    # Configuração do SQLite local
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///plantao.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Limite de 16MB
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'sua_chave_super_ultra_secreta_com_mais_de_32_caracteres_2026')
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True) # garantia de existência da pasta
    
    db.init_app(app)
    
    with app.app_context():
        # Importamos as rotas e modelos aqui dentro para evitar erros
        from . import routes, models

        app.register_blueprint(routes.bp)

        db.create_all() 
        
    return app