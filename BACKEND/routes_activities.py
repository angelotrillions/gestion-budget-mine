from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from database import db
from models import Activite, Projet, Action, DemanderRessource, Depense

bp = Blueprint("activities", __name__)

@bp.get("/all")
@jwt_required()
def get_all_activities():
    """Récupère toutes les activités avec les informations de projet"""
    rows = (db.session.query(Activite, Projet)
            .join(Projet, Activite.id_pro == Projet.id_pro)
            .order_by(Activite.id_activ.desc())
            .all())

    out = []
    for activite, projet in rows:
        out.append({
            "id": activite.id_activ,
            "nom": activite.nom_activ,
            "description": activite.descrip_activ,
            "prev": int(activite.budget_previsionnel or 0),
            "reel": int(activite.budget_reel or 0),
            "statut": activite.statut_activ,
            "date_debut_activ": activite.date_debut_activ.isoformat() if activite.date_debut_activ else None,
            "date_fin_activ": activite.date_fin_activ.isoformat() if activite.date_fin_activ else None,
            "id_projet": projet.id_pro,
            "nom_projet": projet.nom_pro
        })
    return jsonify(out), 200

@bp.get("/<int:projet_id>")
@jwt_required()
def list_activities(projet_id):
    rows = Activite.query.filter_by(id_pro=projet_id).order_by(Activite.id_activ.desc()).all()
    return jsonify([{
        "id_activ": r.id_activ,
        "nom_activ": r.nom_activ,
        "desc_activ": r.descrip_activ,
        "obser_activ": r.observat_activ,
        "date_debut_activ": r.date_debut_activ.isoformat() if r.date_debut_activ else None,
        "date_fin_activ": r.date_fin_activ.isoformat() if r.date_fin_activ else None,
        "statut_activ": r.statut_activ,
        "budget_previsionnel": int(r.budget_previsionnel or 0),
        "budget_reel": int(r.budget_reel or 0)
    } for r in rows])

@bp.post("/<int:projet_id>")
@jwt_required()
def create_activity(projet_id):
    """Creates a new activity for a specific project and initializes its real budget"""
    try:
        d = request.get_json() or {}
        print(f"DEBUG Create Activity for Project {projet_id} - Payload: {d}")
        
        budget_prev = d.get("budget_previsionnel", 0)

        # Validation: forecast budget must not be negative
        try:
            budget_prev = int(budget_prev)
            if budget_prev < 0:
                return jsonify(msg="budget_previsionnel ne peut pas être négatif"), 400
        except (TypeError, ValueError):
            return jsonify(msg="budget_previsionnel invalide"), 400

        from datetime import date
        
        # Start Date Parsing
        date_debut = None
        if d.get("date_debut_activ"):
            try:
                date_debut = date.fromisoformat(d["date_debut_activ"])
            except:
                pass
        
        # End Date Parsing
        date_fin = None
        if d.get("date_fin_activ"):
            try:
                date_fin = date.fromisoformat(d["date_fin_activ"])
            except:
                pass

        a = Activite(
            nom_activ=d.get("nom_activ", "Nouvelle Activité"),
            descrip_activ=d.get("desc_activ"),
            observat_activ=d.get("obser_activ"),
            date_debut_activ=date_debut,
            date_fin_activ=date_fin,
            statut_activ=d.get("statut_activ", "EN_COURS"),
            budget_previsionnel=budget_prev,
            budget_reel=budget_prev,  # INITIALIZATION: Sets the real budget to the forecast value at creation
            id_pro=projet_id
        )
        db.session.add(a)
        db.session.commit()
        print(f"DEBUG Create Activity - Success ID: {a.id_activ}")
        return jsonify(id=a.id_activ), 201
    except Exception as e:
        db.session.rollback()
        print(f"ERROR Create Activity: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"msg": f"Erreur interne: {str(e)}"}), 500

@bp.put("/<int:id_activ>")
@jwt_required()
def update_activity(id_activ):
    """Updates an existing activity's details and budget constraints"""
    try:
        a = db.session.get(Activite, id_activ)
        if not a:
            return jsonify({"msg": "Activité non trouvée"}), 404

        d = request.get_json() or {}
        print(f"DEBUG Update Activity {id_activ} - Payload: {d}")

        from datetime import date

        # Field updates logic
        if "nom_activ" in d:
            a.nom_activ = d["nom_activ"]
        if "desc_activ" in d:
            a.descrip_activ = d["desc_activ"]
        if "obser_activ" in d:
            a.observat_activ = d["obser_activ"]
        
        if "date_debut_activ" in d and d["date_debut_activ"]:
            try:
                a.date_debut_activ = date.fromisoformat(d["date_debut_activ"])
            except Exception as e:
                print(f"DEBUG Update Activity - Error parsing date_debut: {e}")
        
        if "date_fin_activ" in d and d["date_fin_activ"]:
            try:
                a.date_fin_activ = date.fromisoformat(d["date_fin_activ"])
            except Exception as e:
                print(f"DEBUG Update Activity - Error parsing date_fin: {e}")

        if "statut_activ" in d:
            a.statut_activ = d["statut_activ"]

        if "budget_previsionnel" in d:
            try:
                budget_prev = int(d["budget_previsionnel"])
                if budget_prev < 0:
                    return jsonify(msg="budget_previsionnel ne peut pas être négatif"), 400
                a.budget_previsionnel = budget_prev
            except (TypeError, ValueError):
                return jsonify(msg="budget_previsionnel invalide"), 400

        if "budget_reel" in d:
            try:
                budget_reel = int(d["budget_reel"])
                if budget_reel < 0:
                    return jsonify(msg="budget_reel ne peut pas être négatif"), 400
                a.budget_reel = budget_reel
            except (TypeError, ValueError):
                return jsonify(msg="budget_reel invalide"), 400

        db.session.commit()
        return jsonify({"message": "Activité mise à jour avec succès", "id": id_activ}), 200

    except Exception as e:
        db.session.rollback()
        print(f"ERROR Update Activity {id_activ}: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"msg": f"Erreur interne: {str(e)}"}), 500

@bp.delete("/<int:id_activ>")
@jwt_required()
def delete_activity(id_activ):
    """Deletes an activity and its entire hierarchy (expenses, requests, actions)"""
    a = db.session.get(Activite, id_activ)
    if not a:
        return jsonify({"msg": "Activité non trouvée"}), 404

    try:
        # Dependency Cleanup: Delete all associated expenses first
        depenses = Depense.query.join(Action, Depense.id_action == Action.id_action).filter(Action.id_activ == id_activ).all()
        for dep in depenses:
            db.session.delete(dep)

        # Remove direct activity-linked expenses
        depenses_direct = Depense.query.filter_by(id_activ=id_activ).all()
        for dep in depenses_direct:
            db.session.delete(dep)

        # Remove resource requests
        ressources = DemanderRessource.query.filter_by(id_activ=id_activ).all()
        for res in ressources:
            db.session.delete(res)

        # Remove all child actions
        actions = Action.query.filter_by(id_activ=id_activ).all()
        for action in actions:
            db.session.delete(action)

        # Finally, delete the parent activity
        db.session.delete(a)
        db.session.commit()

        return jsonify({"message": "Activité supprimée avec succès"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Erreur lors de la suppression: {str(e)}"}), 500

@bp.get("/item/<int:id_activ>")
@jwt_required()
def get_activity(id_activ):
    """
    GET /activities/item/<id_activ>
    Récupère une activité par son ID
    """
    a = db.session.get(Activite, id_activ)
    if not a:
        return jsonify({"msg": "Activité non trouvée"}), 404

    return jsonify({
        "id": a.id_activ,
        "nom": a.nom_activ,
        "desc_activ": a.descrip_activ,
        "obser_activ": a.observat_activ,
        "prev": int(a.budget_previsionnel or 0),
        "reel": int(a.budget_reel or 0),
        "statut": a.statut_activ,
        "date_debut_activ": a.date_debut_activ.isoformat() if a.date_debut_activ else None,
        "date_fin_activ": a.date_fin_activ.isoformat() if a.date_fin_activ else None,
        "id_projet": a.id_pro
    })


# ===========================================
# RESET AUTO_INCREMENT IDs pour Activités
# ===========================================
@bp.post("/reset-ids")
@jwt_required()
def reset_activity_ids():
    """
    POST /activities/reset-ids
    Réinitialise les AUTO_INCREMENT des tables activités et dépendances à 1
    ATTENTION: Toutes les activités doivent être SUPPRIMÉES!
    """
    try:
        # Vérifier que toutes les tables sont vides
        count_activites = db.session.query(func.count(Activite.id_activ)).scalar() or 0
        count_actions = db.session.query(func.count(Action.id_action)).scalar() or 0
        count_ressources = db.session.query(func.count(DemanderRessource.id_dmdRess)).scalar() or 0
        count_depenses = db.session.query(func.count(Depense.id_dep)).scalar() or 0

        if count_activites > 0 or count_actions > 0 or count_ressources > 0 or count_depenses > 0:
            return jsonify({
                "msg": "ERREUR: Vous devez supprimer TOUTES les activités avant de réinitialiser les IDs!",
                "details": {
                    "activites": count_activites,
                    "actions": count_actions,
                    "ressources": count_ressources,
                    "depenses": count_depenses
                }
            }), 400

        # Reset AUTO_INCREMENT pour activités et tables liées
        db.session.execute(db.text("ALTER TABLE activite AUTO_INCREMENT = 1"))
        db.session.execute(db.text("ALTER TABLE action AUTO_INCREMENT = 1"))
        db.session.execute(db.text("ALTER TABLE demanderessource AUTO_INCREMENT = 1"))
        db.session.execute(db.text("ALTER TABLE depense AUTO_INCREMENT = 1"))
        db.session.commit()

        return jsonify({
            "msg": "✅ IDs réinitialisés avec succès! La prochaine activité aura l'ID 1.",
            "success": True
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "msg": f"Erreur lors de la réinitialisation: {str(e)}"
        }), 500
