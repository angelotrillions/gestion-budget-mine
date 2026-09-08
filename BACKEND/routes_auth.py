from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token      
from database import db
from models import Utilisateur, Role

bp = Blueprint("auth", __name__)

@bp.post("/debug/delete-all-users")
def delete_all_users():
    """DANGER: Delete all users - temporary endpoint for testing"""
    try:
        Role.query.delete()
        Utilisateur.query.delete()
        db.session.commit()
        # Reset AUTO_INCREMENT
        db.session.execute(db.text("ALTER TABLE role AUTO_INCREMENT = 1"))
        db.session.execute(db.text("ALTER TABLE utilisateur AUTO_INCREMENT = 1"))
        db.session.commit()
        return jsonify(msg="✅ Deleted all users and roles!"), 200
    except Exception as e:
        db.session.rollback()
        return jsonify(msg=f"Error: {str(e)}"), 500

@bp.post("/signup")
def signup():
    d = request.get_json() or {}
    if not d.get("email") or not d.get("password"):
        return jsonify(msg="Email et mot de passe requis"), 400

    # optional: check email already exists
    if Utilisateur.query.filter_by(email_ut=d["email"]).first():
        return jsonify(msg="Cet email existe déjà"), 409

    try:
        u = Utilisateur(
            nom_ut=d.get("nom",""),
            prenom_ut=d.get("prenom",""),
            email_ut=d["email"]
        )
        u.set_password(d["password"])
        db.session.add(u)
        db.session.commit()

        # Create role
        r = Role(nom_role="operator", id_ut=u.id_ut)
        db.session.add(r)
        db.session.commit()

        print(f"✅ User created: id={u.id_ut}, email={u.email_ut}")
        print(f"✅ Role created: id={r.id_role}, nom_role={r.nom_role}, id_ut={r.id_ut}")

        return jsonify(id=u.id_ut, email=u.email_ut), 201
    except Exception as e:
        db.session.rollback()
        print(f"❌ SIGNUP ERROR: {str(e)}")
        return jsonify(msg=f"Erreur lors de la création du compte: {str(e)}"), 500

@bp.post("/login")
def login():
    d = request.get_json() or {}
    u = Utilisateur.query.filter_by(email_ut=d.get("email","")).first()
    if not u or not u.check_password(d.get("password","")):
        return jsonify(msg="Email ou mot de passe incorrect"), 401

    # RBAC: Retrieve the user's role for frontend display
    role = Role.query.filter_by(id_ut=u.id_ut).first()
    user_role = role.nom_role if role else "Utilisateur"

    # JWT: Create the token using ONLY the user ID (string) for maximum compatibility
    token = create_access_token(identity=str(u.id_ut))

    print(f"✅ Login: user_id={u.id_ut}, role={user_role}")

    return jsonify(
        access_token=token,
        user={
            "id": u.id_ut,
            "nom": u.nom_ut,
            "prenom": u.prenom_ut,
            "email": u.email_ut,
            "role": user_role  # Role sent in response for frontend UI logic
        }
    ), 200
