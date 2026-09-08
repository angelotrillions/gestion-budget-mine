# routes_roles.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from functools import wraps
from database import db
from models import Utilisateur, Role

bp = Blueprint("roles", __name__)


def _uid():
    ident = get_jwt_identity()
    return ident["id"] if isinstance(ident, dict) else int(ident)


def roles_required(*allowed):
    def wrap(fn):
        @wraps(fn)
        def inner(*a, **k):
            verify_jwt_in_request()
            uid = _uid()
            r = Role.query.filter_by(id_ut=uid).first()
            if not r or r.nom_role not in allowed:
                return jsonify(msg="forbidden"), 403
            return fn(*a, **k)
        return inner
    return wrap


@bp.post("/make_me_admin")
@jwt_required()
def make_me_admin():
    uid = _uid()
    r = Role.query.filter_by(id_ut=uid).first()
    if not r:
        r = Role(nom_role="admin", id_ut=uid)
        db.session.add(r)
    else:
        r.nom_role = "admin"
    db.session.commit()
    return jsonify(id=uid, role="admin"), 200


@bp.get("/me")
@jwt_required()
def my_role():
    uid = _uid()
    u = Utilisateur.query.get(uid)
    r = Role.query.filter_by(id_ut=uid).first()

    if not u:
        return jsonify(msg="Utilisateur non trouvé"), 404

    # DEBUG: Afaka fafana rehefa vita ny test
    print(f"DEBUG USER DATA: id={uid}, nom_ut='{u.nom_ut}', prenom_ut='{u.prenom_ut}', email='{u.email_ut}'")

    return jsonify(
        id=uid,
        nom=u.nom_ut,
        prenom=u.prenom_ut,
        email=u.email_ut,
        role=(r.nom_role if r else None),
        avatar_url=u.avatar_url
    ), 200

@bp.post("/assign")
@jwt_required()
@roles_required("admin")
def assign_role():
    d = request.get_json() or {}
    uid = int(d.get("user_id", 0))
    role = (d.get("role") or "").lower()
    if role not in ("admin", "manager", "operator", "viewer"):
        return jsonify(msg="invalid role"), 400
    u = Utilisateur.query.get_or_404(uid)
    r = Role.query.filter_by(id_ut=u.id_ut).first()
    if not r:
        r = Role(nom_role=role, id_ut=u.id_ut)
        db.session.add(r)
    else:
        r.nom_role = role
    db.session.commit()
    return jsonify(user=u.id_ut, role=r.nom_role), 200

# ---- (Admin) list user+role
@bp.get("/users")
@jwt_required()
@roles_required("admin")
def list_users():
    rows = db.session.query(Utilisateur, Role).outerjoin(Role, Role.id_ut==Utilisateur.id_ut).all()
    out = []
    for u, r in rows:
        out.append({"id": u.id_ut, "nom": u.nom_ut, "prenom": u.prenom_ut, "email": u.email_ut,
                    "role": (r.nom_role if r else None)})
    return jsonify(out), 200

# example route need login
@bp.get("/admin-ping")
@jwt_required()
@roles_required("admin")
def admin_ping():
    return jsonify(ping="ok-admin"), 200
