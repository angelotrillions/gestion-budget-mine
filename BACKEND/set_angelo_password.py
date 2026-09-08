from app import app
from database import db
from models import Utilisateur, Role

with app.app_context():
    email = "angelo@gmail.com"
    password = "angelo"
    user = Utilisateur.query.filter_by(email_ut=email).first()
    
    if user:
        user.set_password(password)
        db.session.commit()
        print(f"✅ Mot de passe ho an'ny {email} dia novaina ho: {password}")
    else:
        new_admin = Utilisateur(
            nom_ut="Angelo",
            prenom_ut="Admin",
            email_ut=email
        )
        new_admin.set_password(password)
        db.session.add(new_admin)
        db.session.flush()

        admin_role = Role(nom_role="ADMIN", id_ut=new_admin.id_ut)
        db.session.add(admin_role)
        db.session.commit()
        print(f"✅ Mpampiasa vaovao voaforona: {email} / {password} ary nomena andraikitra ADMIN")
