"""
Verification endpoint for execution rate logic
"""
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from database import db
from models import Projet, Activite, Action

bp = Blueprint("verify", __name__)

@bp.get("/taux-execution")
@jwt_required()
def verify_taux_execution():
    """
    Endpoint to verify execution rate calculations.
    Returns detailed data for every project to ensure formula correctness.
    """
    projets = Projet.query.order_by(Projet.id_pro.desc()).all()

    result = {
        "nb_projets": len(projets),
        "projets": []
    }

    for projet in projets:
        # 1. Project allocated budget
        budget_alloue = int(projet.montant_budget or 0)

        # 2. Activity totals
        totals = db.session.query(
            func.coalesce(func.sum(Activite.budget_previsionnel), 0),
            func.coalesce(func.sum(Activite.budget_reel), 0)
        ).filter(Activite.id_pro == projet.id_pro).one()

        budget_prev_total = int(totals[0] or 0)
        budget_reel_total = int(totals[1] or 0)

        # 3. ENTREE (Income) Actions
        entrees = db.session.query(
            func.coalesce(func.sum(Action.montant_transi_action), 0)
        ).join(Activite, Activite.id_activ == Action.id_activ)\
         .filter(Activite.id_pro == projet.id_pro, Action.type_action == "ENTREE")\
         .scalar() or 0
        entrees = int(entrees)

        # 4. SORTIE (Expenditure) Actions
        sorties = db.session.query(
            func.coalesce(func.sum(Action.montant_transi_action), 0)
        ).join(Activite, Activite.id_activ == Action.id_activ)\
         .filter(Activite.id_pro == projet.id_pro, Action.type_action == "SORTIE")\
         .scalar() or 0
        sorties = int(sorties)

        # 5. Initial Budget Calculation
        # Initial = Remaining + Total Spent
        budget_initial = budget_reel_total + sorties

        # 6. Execution Rate Calculation
        if budget_initial > 0:
            taux = (sorties / budget_initial) * 100
            taux = max(0.0, min(100.0, taux))
            taux = round(taux, 2)
        else:
            taux = 0.0

        # 7. Detailed Activity Breakdown
        activites = Activite.query.filter_by(id_pro=projet.id_pro).all()
        activites_detail = []

        for act in activites:
            act_prev = int(act.budget_previsionnel or 0)
            act_reel = int(act.budget_reel or 0)

            # Actions for this specific activity
            act_entrees = db.session.query(
                func.coalesce(func.sum(Action.montant_transi_action), 0)
            ).filter(Action.id_activ == act.id_activ, Action.type_action == "ENTREE")\
             .scalar() or 0
            act_entrees = int(act_entrees)

            act_sorties = db.session.query(
                func.coalesce(func.sum(Action.montant_transi_action), 0)
            ).filter(Action.id_activ == act.id_activ, Action.type_action == "SORTIE")\
             .scalar() or 0
            act_sorties = int(act_sorties)

            # Rate for this specific activity
            act_budget_initial = act_reel + act_sorties
            if act_budget_initial > 0:
                act_taux = (act_sorties / act_budget_initial) * 100
                act_taux = round(act_taux, 2)
            else:
                act_taux = 0.0

            # List individual actions
            actions = Action.query.filter_by(id_activ=act.id_activ).all()
            actions_list = []
            for action in actions:
                actions_list.append({
                    "nom": action.nom_action,
                    "type": action.type_action,
                    "montant": int(action.montant_transi_action or 0),
                    "date": action.date_action.strftime('%Y-%m-%d') if action.date_action else None
                })

            activites_detail.append({
                "nom": act.nom_activ,
                "budget_previsionnel": act_prev,
                "budget_reel": act_reel,
                "entrees": act_entrees,
                "sorties": act_sorties,
                "budget_initial": act_budget_initial,
                "taux": act_taux,
                "actions": actions_list
            })

        result["projets"].append({
            "id": projet.id_pro,
            "nom": projet.nom_pro,
            "budget_alloue": budget_alloue,
            "budget_previsionnel_total": budget_prev_total,
            "budget_reel_total": budget_reel_total,
            "entrees_total": entrees,
            "sorties_total": sorties,
            "budget_initial": budget_initial,
            "taux_execution": taux,
            "calcul": {
                "formule": "(Sorties / Budget Initial) × 100",
                "detail": f"({sorties} / {budget_initial}) × 100 = {taux}%",
                "verification": f"{taux}% spent, {round(100 - taux, 2)}% remaining"
            },
            "activites": activites_detail
        })

    return jsonify(result)
