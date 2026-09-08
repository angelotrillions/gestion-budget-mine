from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from models import Utilisateur, Role
from database import db


def require_role(*allowed_roles):
    """
    Decorator to verify that the user has one of the allowed roles.
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            # Verify that the JWT is valid
            verify_jwt_in_request()

            # =================================================================
            # JWT Identity Parsing (Handles both string and dictionary formats)
            # =================================================================
            ident = get_jwt_identity()
            try:
                # If dict: extract 'id'. If string: convert to int
                user_id = ident["id"] if isinstance(ident, dict) else int(ident)
            except (ValueError, TypeError):
                return jsonify({"msg": "JWT identity format error", "error": "JWT_FORMAT_INVALID"}), 401
            # =================================================================


            # Retrieve user
            user = db.session.get(Utilisateur, user_id)
            if not user:
                return jsonify({
                    "msg": "Utilisateur non trouvé",
                    "error": "USER_NOT_FOUND"
                }), 404

            # Retrieve user role via id_ut
            role = Role.query.filter_by(id_ut=user_id).first()
            if not role:
                return jsonify({
                    "msg": "Aucun rôle attribué à cet utilisateur",
                    "error": "NO_ROLE_ASSIGNED"
                }), 403

            # RBAC Check: Case-Insensitive comparison
            user_role = role.nom_role.upper() 
            upper_allowed_roles = [r.upper() for r in allowed_roles]

            print(f"[DEBUG RBAC] User: {user.email_ut}, Role: {user_role}, Allowed: {upper_allowed_roles}")

            # Verify if the user's role is in the list of authorized roles
            if user_role not in upper_allowed_roles:
                return jsonify({
                    "msg": f"Accès refusé. Rôle requis: {', '.join(allowed_roles)}. Votre rôle: {role.nom_role}",
                    "error": "INSUFFICIENT_PERMISSIONS",
                    "required_roles": list(allowed_roles),
                    "user_role": role.nom_role
                }), 403

            # If authorized, execute the original function
            return fn(*args, **kwargs)

        return wrapper
    return decorator


# GUARDS - Logic Validation

def guard_anti_negative(value, field_name="montant"):
    """
    Guard 1: Anti-Negative
    Verifies that a value is not negative.
    """
    try:
        numeric_value = float(value) if value is not None else 0

        if numeric_value < 0:
            return False, jsonify({
                "msg": f"❌ {field_name} ne peut pas être négatif",
                "error": "NEGATIVE_VALUE_NOT_ALLOWED",
                "field": field_name,
                "value": numeric_value
            }), 400

        return True, None, None
    except (TypeError, ValueError):
        return False, jsonify({
            "msg": f"❌ {field_name} invalide",
            "error": "INVALID_VALUE",
            "field": field_name
        }), 400


def guard_budget_sufficient(activite, montant, operation="SORTIE"):
    """
    Guard 2: Insufficient Budget
    Verifies that an activity has enough budget for an operation.
    """
    if operation == "SORTIE":
        budget_actuel = int(activite.budget_reel or 0)
        montant_int = int(montant)

        if budget_actuel < montant_int:
            return False, jsonify({
                "msg": f"❌ Budget insuffisant pour cette opération",
                "error": "INSUFFICIENT_BUDGET",
                "activite": activite.nom_activ,
                "budget_disponible": budget_actuel,
                "montant_requis": montant_int,
                "deficit": montant_int - budget_actuel
            }), 400

    return True, None, None


def get_user_role(user_id):
    """
    Retrieves the role of a user.
    """
    role = Role.query.filter_by(id_ut=user_id).first()
    return role.nom_role if role else None