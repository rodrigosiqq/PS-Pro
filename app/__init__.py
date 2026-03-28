from flask import Flask
from .database import db

def create_app():

    app = Flask(__name__)
    
    # Configuração do SQLite local
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///plantao.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        # Importamos as rotas e modelos aqui dentro para evitar erros
        from . import routes, models

        app.register_blueprint(routes.bp)

        db.create_all() 
        
    return app