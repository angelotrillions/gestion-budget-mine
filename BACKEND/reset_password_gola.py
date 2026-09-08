from app import app
from database import db
from models import Utilisateur

with app.app_context():
    user = Utilisateur.query.filter_by(email_ut="gola@gmail.com").first()
    if user:
        user.set_password("admin123")
        db.session.commit()
        print("✅ Mot de passe ho an'ny gola@gmail.com dia novaina ho: admin123")
    else:
        print("❌ Tsy hita io email io.")
