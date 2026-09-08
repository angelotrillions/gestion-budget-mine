from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
import os
from database import db

migrate = Migrate()
jwt = JWTManager()

def create_app():
    load_dotenv()
    app = Flask(__name__)

    import os
    from flask import send_from_directory
    @app.route('/uploads/<path:filename>')
    def serve_uploads(filename):
        return send_from_directory(os.path.join(app.root_path, 'uploads'), filename)

    # Enable CORS - permissive configuration for testing (all localhost ports allowed)
    CORS(app,
         origins=["http://localhost:5173", "http://127.0.0.1:5173",
                  "http://localhost:5174", "http://127.0.0.1:5174",
                  "http://localhost:5175", "http://127.0.0.1:5175",
                  "http://localhost:5176", "http://127.0.0.1:5176",
                  "http://localhost:5177", "http://127.0.0.1:5177",
                  "http://localhost:5178", "http://127.0.0.1:5178",
                  "http://localhost:5179", "http://127.0.0.1:5179",
                  "http://localhost:5180", "http://127.0.0.1:5180"],
         supports_credentials=True,
         allow_headers=["Content-Type", "Authorization", "Access-Control-Allow-Credentials"],
         methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}"
        f"@{os.getenv('DB_HOST')}/{os.getenv('DB_NAME')}?charset=utf8mb4"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    

    #  keep token 
    from datetime import timedelta
    h = int(os.getenv("JWT_ACCESS_TOKEN_HOURS", "8"))
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=h)

    from models import Utilisateur, Role  # noqa: F401
    from routes_auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")
    
    from routes_projects import bp as projects_bp
    app.register_blueprint(projects_bp, url_prefix="/projects")

    from routes_activities import bp as activities_bp
    app.register_blueprint(activities_bp, url_prefix="/activities")

    from routes_actions import bp as actions_bp
    app.register_blueprint(actions_bp, url_prefix="/actions")


    from routes_depenses import bp as depenses_bp
    app.register_blueprint(depenses_bp, url_prefix="/depenses")
    
    from routes_reports import bp as reports_bp
    app.register_blueprint(reports_bp, url_prefix="/reports")
    
    from routes_roles import bp as roles_bp
    app.register_blueprint(roles_bp, url_prefix="/roles")
    
    from routes_demandes_db import bp as demandes_db_bp
    app.register_blueprint(demandes_db_bp, url_prefix="/demandes_db")

    from routes_dashboard import bp as dashboard_bp
    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")

    from routes_admin import bp as admin_bp
    app.register_blueprint(admin_bp, url_prefix="/admin")

    from routes_users import bp as users_bp
    app.register_blueprint(users_bp, url_prefix="/utilisateurs")

    from routes_ressources import bp as ressources_bp
    app.register_blueprint(ressources_bp, url_prefix="/ressources")

    from routes_verify import bp as verify_bp
    app.register_blueprint(verify_bp, url_prefix="/verify")

    return app

app = create_app()

if __name__ == "__main__":
    # Start without reloader to prevent potential issues in development
    app.run(debug=True, use_reloader=False, host="0.0.0.0")

