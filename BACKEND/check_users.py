from app import app
from database import db
from models import Utilisateur

with app.app_context():
    users = Utilisateur.query.all()
    if not users:
        print("No users found.")
    for u in users:
        print(f"Name: {u.nom_ut} {u.prenom_ut} | Email: {u.email_ut}")
