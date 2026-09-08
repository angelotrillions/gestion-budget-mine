from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from database import db
from models import DemanderRessource, Depense, Action, Activite, Projet, Financeur
from rbac import require_role

bp = Blueprint("admin", __name__)


@bp.delete("/clear-all-data")
@jwt_required()
@require_role('Admin')  # RBAC: Only Admins can purge the database
def clear_all_data():
    """
    DELETE /admin/clear-all-data

    WARNING: Deletes ALL data (projects, activities, actions, expenses, resources).
    Retains only users and their role assignments.

    Deletion Order (Respects Foreign Key constraints):
    1. DemanderRessource (Resource Requests)
    2. Depense (Expenses)
    3. Action (Financial Actions)
    4. Activite (Activities)
    5. Projet (Projects)
    6. Financeur (Funders)
    """
    try:
        # 1. Purge Resource Requests
        count_ressources = DemanderRessource.query.delete()

        # 2. Purge Expenses
        count_depenses = Depense.query.delete()

        # 3. Purge Financial Actions
        count_actions = Action.query.delete()

        # 4. Purge Activities
        count_activites = Activite.query.delete()

        # 5. Purge Projects
        count_projets = Projet.query.delete()

        # 6. Purge Funders
        count_financeurs = Financeur.query.delete()

        # Commit all deletions
        db.session.commit()

        return jsonify({
            "message": "✅ All data has been successfully deleted",
            "deleted": {
                "projets": count_projets,
                "activites": count_activites,
                "actions": count_actions,
                "depenses": count_depenses,
                "ressources": count_ressources,
                "financeurs": count_financeurs
            }
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "msg": f"Error during deletion: {str(e)}"
        }), 500


@bp.post("/reset-auto-increment")
@jwt_required()
def reset_auto_increment():
    """
    POST /admin/reset-auto-increment

    Resets AUTO_INCREMENT counters for all tables to 1.
    WARNING: This should ONLY be used after purging all data.
    """
    try:
        # List of core business tables
        tables = [
            'demanderessource',
            'depense',
            'action',
            'activite',
            'projet',
            'financeur'
        ]

        # Reset AUTO_INCREMENT for each table in the list
        for table in tables:
            db.session.execute(db.text(f"ALTER TABLE {table} AUTO_INCREMENT = 1"))

        db.session.commit()

        return jsonify({
            "message": "✅ AUTO_INCREMENT reset for all tables",
            "tables": tables
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "msg": f"Error during reset: {str(e)}"
        }), 500
