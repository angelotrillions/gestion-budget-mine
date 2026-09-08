from app import app
from database import db
from models import Utilisateur, Role

users = [
    {"email": "admin@test.com", "password": "admin123", "nom": "Admin", "prenom": "System", "role": "Admin"},
    {"email": "manager@test.com", "password": "manager123", "nom": "Manager", "prenom": "IT", "role": "IT Manager"},
    {"email": "user@test.com", "password": "user123", "nom": "User", "prenom": "Test", "role": "User"}
]

with app.app_context():
    for u in users:
        user = Utilisateur.query.filter_by(email_ut=u["email"]).first()
        if not user:
            user = Utilisateur(nom_ut=u["nom"], prenom_ut=u["prenom"], email_ut=u["email"])
            user.set_password(u["password"])
            db.session.add(user)
            db.session.flush()
        
        role = Role.query.filter_by(id_ut=user.id_ut).first()
        if role:
            role.nom_role = u["role"]
            role.description = u["role"]
        else:
            role = Role(nom_role=u["role"], description=u["role"], id_ut=user.id_ut)
            db.session.add(role)
    db.session.commit()
    print("Test users and roles set up successfully!")
