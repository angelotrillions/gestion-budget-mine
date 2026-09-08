"""
Utilitaires globaux pour l'application
"""
from flask_jwt_extended import get_jwt_identity


def get_current_user_id():
    """
    Récupère l'ID de l'utilisateur actuel depuis le JWT
    Gère à la fois l'ancien format (string) et le nouveau format (dict avec id et role)

    Returns:
        int: ID de l'utilisateur
    """
    ident = get_jwt_identity()
    if isinstance(ident, dict):
        return ident.get("id")
    return int(ident)


def get_current_user_role():
    """
    Récupère le rôle de l'utilisateur actuel depuis le JWT

    Returns:
        str: Nom du rôle ou None si non disponible
    """
    ident = get_jwt_identity()
    if isinstance(ident, dict):
        return ident.get("role")
    return None
