from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models import Utilisateur, Role

bp = Blueprint("users", __name__)


@bp.get("/")
@jwt_required()
def get_all_users():
    """
    GET /utilisateurs
    Retourne: liste de tous les utilisateurs (pour dropdown responsable)
    """
    users = db.session.query(
        Utilisateur.id_ut,
        Utilisateur.nom_ut,
        Utilisateur.prenom_ut,
        Utilisateur.email_ut
    ).order_by(Utilisateur.nom_ut, Utilisateur.prenom_ut).all()

    result = []
    for u in users:
        nom_complet = f"{u.nom_ut or ''} {u.prenom_ut or ''}".strip() or u.email_ut
        result.append({
            "id": u.id_ut,
            "nom_complet": nom_complet,
            "nom": u.nom_ut or "",
            "prenom": u.prenom_ut or "",
            "email": u.email_ut
        })

    return jsonify(result)

import os
from werkzeug.utils import secure_filename

@bp.post('/me/avatar')
@jwt_required()
def upload_avatar():
    ident = get_jwt_identity()
    uid = ident['id'] if isinstance(ident, dict) else int(ident)
    u = Utilisateur.query.get(uid)
    if not u:
        return jsonify(msg='Utilisateur non trouvé'), 404
        
    if 'avatar' not in request.files:
        return jsonify(msg='Aucune image fournie'), 400
        
    file = request.files['avatar']
    if file.filename == '':
        return jsonify(msg='Fichier vide'), 400
        
    if file:
        from flask import current_app
        filename = secure_filename(f"{uid}_{file.filename}")
        upload_folder = os.path.join(current_app.root_path, 'uploads', 'avatars')
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)
        
        avatar_url = f"/uploads/avatars/{filename}"
        u.avatar_url = avatar_url
        db.session.commit()
        return jsonify(msg='Avatar mis à jour avec succès', avatar_url=avatar_url), 200
