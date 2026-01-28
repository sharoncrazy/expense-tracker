
from flask import Flask
from flask_login import LoginManager
from app.config import Config
from app.db import close_db
# from app.models.user import User
from types import SimpleNamespace


from .routes.auth.routes import auth_bp
from .routes.core.categories import categories_bp
from .routes.core.expences import expenses_bp
from .routes.core.summaries import summaries_bp
from app.models.user import User

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'  

    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.get_by_id(int(user_id))

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(categories_bp, url_prefix='/categories')
    app.register_blueprint(expenses_bp, url_prefix='/expenses')
    app.register_blueprint(summaries_bp, url_prefix='/summaries')

    
    app.teardown_appcontext(close_db)

    @app.route('/')
    def home():
        return {"message": "Expense Tracker API is running! Use /auth/register to start."}

    return app