from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from datetime import datetime
from database import db
from models import (
    Projet, Activite, Action, DemanderRessource, Utilisateur, Depense
)

bp = Blueprint("dashboard", __name__)


def taux_execution(budget_previsionnel, budget_reel):
    """
    Calculates the execution rate (percentage of the budget spent).

    Logic:
    - budget_previsionnel: initial planned budget
    - budget_reel: remaining/available budget
    - budget_spent: budget_previsionnel - budget_reel
    - rate: (budget_spent / budget_previsionnel) * 100
    - The rate is no longer capped at 100% to allow for overrun visibility.
    """
    try:
        if not budget_previsionnel or budget_previsionnel == 0:
            return 0.0
        budget_spent = budget_previsionnel - budget_reel
        taux = (budget_spent / budget_previsionnel) * 100
        # Only cap the minimum at 0%
        taux = max(0.0, taux)
        return round(taux, 2)
    except Exception:
        return 0.0


# ==========================================
# STEP 1: Budget Overview
# ==========================================
@bp.get("/overview")
@jwt_required()
def overview():
    """
    Endpoint: /dashboard/overview
    Returns: budget_total, amount_spent, remaining_budget, execution_rate
    """
    # Total allocated budget (sum of budget amounts for all projects)
    budget_total = db.session.query(
        func.coalesce(func.sum(Projet.montant_budget), 0)
    ).scalar() or 0
    budget_total = int(budget_total)

    # Amount spent = sum of SORTIE actions
    montant_depense = db.session.query(
        func.coalesce(func.sum(Action.montant_transi_action), 0)
    ).filter(Action.type_action == "SORTIE").scalar() or 0
    montant_depense = int(montant_depense)

    # Remaining budget = Total Budget - Amount Spent (Strict Requirement: Green = Blue - Red)
    budget_restant = budget_total - montant_depense

    # Global execution rate
    taux_exec = taux_execution(budget_total, budget_restant)

    # Total actions count
    total_actions = db.session.query(func.count(Action.id_action)).scalar() or 0

    return jsonify({
        "budget_total": budget_total,
        "montant_depense": montant_depense,
        "budget_restant": budget_restant,
        "taux_execution": taux_exec,
        "total_actions": total_actions
    })


# ==========================================
# STEP 2: Reporting & Budget Evolution
# ==========================================
@bp.get("/reports")
@jwt_required()
def reports():
    """
    Endpoint: /dashboard/reports
    Returns: project comparison, monthly evolution, distribution
    """
    # Filters
    type_filter = request.args.get("type")
    statut_filter = request.args.get("statut")

    # Project comparison
    query = db.session.query(
        Projet.id_pro,
        Projet.nom_pro,
        Projet.montant_budget,
        Projet.type_pro,
        Projet.statut_pro
    )

    if type_filter:
        query = query.filter(Projet.type_pro == type_filter)
    if statut_filter:
        query = query.filter(Projet.statut_pro == statut_filter)

    rows = (query.order_by(Projet.id_pro.desc())
            .all())

    comparatif = []
    repartition = {}

    for r in rows:
        alloue = int(r.montant_budget or 0)

        # Calculate the amount spent from SORTIE actions for this project
        depense = db.session.query(
            func.coalesce(func.sum(Action.montant_transi_action), 0)
        ).join(Activite, Activite.id_activ == Action.id_activ)\
         .filter(Activite.id_pro == r.id_pro, Action.type_action == "SORTIE")\
         .scalar() or 0
        depense = int(depense)

        # Remaining Budget = Allocated - Spent (Strict Requirement: Green = Blue - Red)
        restant = alloue - depense
        
        # Calculate execution rate based on allocated budget and expenditure
        taux = taux_execution(alloue, restant)

        comparatif.append({
            "id": r.id_pro,
            "projet": r.nom_pro,
            "alloue": alloue,
            "depense": depense,
            "restant": restant,
            "taux": taux,
            "type": r.type_pro,
            "statut": r.statut_pro
        })

        # Budget distribution per project (percentage)
        repartition[r.nom_pro] = alloue

    return jsonify({
        "comparatif": comparatif,
        "repartition": repartition
    })


# ==========================================
# STEP 3: Detailed Resources
# ==========================================
@bp.get("/ressources")
@jwt_required()
def ressources():
    """
    Endpoint: /dashboard/ressources
    Returns: resource list with type, quantity, cost, status
    """
    # Retrieve all resource requests with activity and project info
    demandes = db.session.query(
        DemanderRessource.id_dmdRess,
        DemanderRessource.designation,
        DemanderRessource.type_ressource,
        DemanderRessource.quant_prev,
        DemanderRessource.quant_reelle,
        DemanderRessource.prix_unitaire_prev,
        DemanderRessource.prix_unitaire_reelle,
        DemanderRessource.prix_total_prev,
        DemanderRessource.prix_total_reel,
        DemanderRessource.statut,
        DemanderRessource.created_at,
        Activite.nom_activ,
        Projet.nom_pro
    ).outerjoin(Activite, Activite.id_activ == DemanderRessource.id_activ)\
     .outerjoin(Projet, Projet.id_pro == Activite.id_pro)\
     .order_by(DemanderRessource.created_at.desc())\
     .all()

    ressources_list = []
    for d in demandes:
        ressources_list.append({
            "id": d.id_dmdRess,
            "designation": d.designation,
            "type": d.type_ressource,
            "quantite_prevue": d.quant_prev or 0,
            "quantite_reelle": d.quant_reelle or 0,
            "cout_unitaire": int(d.prix_unitaire_prev or 0),
            "cout_unitaire_reel": int(d.prix_unitaire_reelle or 0) if d.prix_unitaire_reelle else None,
            "prix_total_prev": int(d.prix_total_prev or 0),
            "prix_total_reel": int(d.prix_total_reel or 0) if d.prix_total_reel else None,
            "statut": d.statut,
            "nom_activite": d.nom_activ or "N/A",
            "nom_projet": d.nom_pro or "N/A",
            "date_creation": d.created_at.strftime('%Y-%m-%d') if d.created_at else None
        })

    return jsonify({
        "ressources": ressources_list
    })


# ==========================================
# STEP 4: Alerts & Notifications
# This logic serves as a backend watchdog to identify critical project issues.
# ==========================================
@bp.get("/alerts")
@jwt_required()
def alerts():
    """
    Endpoint: /dashboard/alerts
    Returns: critical budget overruns, late activities, and pending resource requests.
    This acts as an automated monitoring system for project health.
    """
    alertes = []

    # 1. Budget Alerts (Overruns and Critical Alerts)
    # This block scans projects for expenditure exceeding the allocated budget.
    projets = db.session.query(
        Projet.id_pro,
        Projet.nom_pro,
        Projet.montant_budget
    ).all()

    for p in projets:
        alloue = int(p.montant_budget or 0)
        
        # Calculate the amount spent from SORTIE actions for this project
        depense = db.session.query(
            func.coalesce(func.sum(Action.montant_transi_action), 0)
        ).join(Activite, Activite.id_activ == Action.id_activ)\
         .filter(Activite.id_pro == p.id_pro, Action.type_action == "SORTIE")\
         .scalar() or 0
        depense = int(depense)

        restant = alloue - depense
        taux = taux_execution(alloue, restant)

        # Critical Overrun: Spent more than 100% of the allocated budget
        if depense > alloue:
            alertes.append({
                "id": p.id_pro,
                "type": "DEPASSEMENT",
                "nom": p.nom_pro,
                "message": f"Attention: Budget dépassé pour {p.nom_pro} (+{depense - alloue} Ar)",
                "couleur": "rouge"
            })
        # Critical Alert: Budget usage reached 95%
        elif taux >= 95:
            alertes.append({
                "id": p.id_pro,
                "type": "CRITIQUE",
                "nom": p.nom_pro,
                "message": f"Attention: Budget critique pour {p.nom_pro} ({taux}% utilisé)",
                "couleur": "rouge"
            })
        # Warning: Budget usage reached 80%
        elif taux >= 80:
            alertes.append({
                "id": p.id_pro,
                "type": "WARNING",
                "nom": p.nom_pro,
                "message": f"Budget à {taux}% d'exécution ({restant} Ar restant)",
                "couleur": "orange"
            })

    # 2. DELAY Alerts (ongoing activities whose end date has passed)
    # Monitors activity timelines and flags those that are overdue.
    today = datetime.now().date()
    activites_retard = db.session.query(
        Activite.id_activ,
        Activite.nom_activ,
        Activite.date_fin_activ,
        Projet.nom_pro
    ).join(Projet, Projet.id_pro == Activite.id_pro)\
     .filter(
         Activite.statut_activ == "EN_COURS",
         Activite.date_fin_activ.isnot(None),
         Activite.date_fin_activ < today
     ).all()

    for act in activites_retard:
        date_fin = act.date_fin_activ
        joursRetard = (today - date_fin).days
        alertes.append({
            "id": act.id_activ,
            "type": "RETARD",
            "nom": f"{act.nom_activ} ({act.nom_pro})",
            "message": f"En retard de {joursRetard} jour(s) (échéance: {date_fin.strftime('%Y-%m-%d')})",
            "couleur": "orange"
        })

    # 3. Pending requests watchdog
    demandes_en_attente = db.session.query(
        func.count(DemanderRessource.id_dmdRess)
    ).filter(DemanderRessource.statut == "PENDING").scalar() or 0

    return jsonify({
        "alertes": alertes,
        "demandes_en_attente": demandes_en_attente
    })


# ==========================================
# STEP 5: History / Audit
# ==========================================
@bp.get("/users")
@jwt_required()
def history_users():
    """
    Endpoint: /dashboard/users
    Returns: list of users who created actions (for filtering)
    """
    # Retrieve all users who have created at least one action
    users = db.session.query(
        Utilisateur.id_ut,
        Utilisateur.nom_ut,
        Utilisateur.prenom_ut
    ).join(Action, Action.created_by == Utilisateur.id_ut)\
     .distinct()\
     .order_by(Utilisateur.nom_ut)\
     .all()

    users_list = []
    for u in users:
        nom_complet = f"{u.nom_ut or ''} {u.prenom_ut or ''}".strip()
        if nom_complet:
            users_list.append({
                "id": u.id_ut,
                "nom": nom_complet
            })

    return jsonify({
        "users": users_list
    })


@bp.get("/history")
@jwt_required()
def history():
    """
    Endpoint: /dashboard/history
    Returns: action history with user, date, type, amount
    Supports filtering by date and user via query params
    """
    # Query params for filters
    date_debut = request.args.get('date_debut', None)
    date_fin = request.args.get('date_fin', None)
    utilisateur_id = request.args.get('utilisateur_id', None)
    search_query = request.args.get('search', None)

    # Base query
    query = db.session.query(
        Action.id_action,
        Action.nom_action,
        Action.description_action,
        Action.type_action,
        Action.categorie_action,
        Action.montant_transi_action,
        Action.date_action,
        Utilisateur.id_ut,
        Utilisateur.nom_ut,
        Utilisateur.prenom_ut,
        Activite.nom_activ,
        Projet.nom_pro
    ).outerjoin(Utilisateur, Utilisateur.id_ut == Action.created_by)\
     .outerjoin(Activite, Activite.id_activ == Action.id_activ)\
     .outerjoin(Projet, Projet.id_pro == Activite.id_pro)

    # Filters
    if search_query:
        search_term = f"%{search_query}%"
        query = query.filter(
            or_(
                Action.nom_action.ilike(search_term),
                Activite.nom_activ.ilike(search_term),
                Action.categorie_action.ilike(search_term)
            )
        )

    if date_debut:
        try:
            date_debut_obj = datetime.strptime(date_debut, '%Y-%m-%d').date()
            query = query.filter(Action.date_action >= date_debut_obj)
        except:
            pass

    if date_fin:
        try:
            date_fin_obj = datetime.strptime(date_fin, '%Y-%m-%d').date()
            query = query.filter(Action.date_action <= date_fin_obj)
        except:
            pass

    if utilisateur_id:
        try:
            query = query.filter(Action.created_by == int(utilisateur_id))
        except:
            pass

    actions = query.order_by(Action.date_action.desc(), Action.id_action.desc()).all()

    history_list = []
    for act in actions:
        utilisateur_nom = f"{act.nom_ut or ''} {act.prenom_ut or ''}".strip() or "System"
        history_list.append({
            "id": act.id_action,
            "utilisateur": utilisateur_nom,
            "utilisateur_id": act.id_ut,
            "date": act.date_action.strftime('%Y-%m-%d') if act.date_action else None,
            "action": act.nom_action or "N/A",
            "description": act.description_action,
            "type": act.type_action,
            "categorie": act.categorie_action,
            "montant": int(act.montant_transi_action or 0),
            "nom_activite": act.nom_activ or "N/A",
            "nom_projet": act.nom_pro or "N/A"
        })

    return jsonify({
        "actions": history_list
    })


# ==========================================
# STEP 6: Active Projects & Activities
# ==========================================
@bp.get("/active")
@jwt_required()
def active():
    """
    Endpoint: /dashboard/active
    Returns: only ongoing projects and activities
    """
    # 1. Active projects (status = EN_COURS)
    # Retrieves initial allocated budget (montant_budget)
    projets = db.session.query(
        Projet.id_pro,
        Projet.nom_pro,
        Projet.statut_pro,
        Projet.montant_budget
    ).filter(Projet.statut_pro == "EN_COURS").all()

    projets_list = []
    for p in projets:
        projets_list.append({
            "id": p.id_pro,
            "nom": p.nom_pro,
            "statut": p.statut_pro,
            "budget": int(p.montant_budget or 0)
        })

    # 2. Ongoing activities (status = EN_COURS)
    # Dynamic Calculation: Remaining Budget = Activity Budget - Sum(SORTIE Expenditure)
    activites = db.session.query(
        Activite.id_activ,
        Activite.nom_activ,
        Activite.statut_activ,
        Activite.budget_previsionnel,
        Projet.nom_pro
    ).join(Projet, Projet.id_pro == Activite.id_pro)\
     .filter(Activite.statut_activ == "EN_COURS").all()

    activites_list = []
    for act in activites:
        # Calculate cumulative expenditure (SORTIE) for this activity
        total_depense = db.session.query(
            func.coalesce(func.sum(Action.montant_transi_action), 0)
        ).filter(
            Action.id_activ == act.id_activ,
            Action.type_action == "SORTIE"
        ).scalar() or 0
        
        budget_prev = int(act.budget_previsionnel or 0)
        budget_restant = budget_prev - int(total_depense)

        activites_list.append({
            "id": act.id_activ,
            "nom": act.nom_activ,
            "statut": act.statut_activ,
            "reel": budget_restant,
            "nom_projet": act.nom_pro
        })

    return jsonify({
        "projets": projets_list,
        "activites": activites_list
    })


# ==========================================
# STEP 7: KPI & Budget Gap
# ==========================================
@bp.get("/kpi")
@jwt_required()
def kpi():
    """
    Endpoint: /dashboard/kpi
    Returns: budget gap, savings, global rate, average budget
    """
    # Total count of projects
    nb_projets = db.session.query(func.count(Projet.id_pro)).scalar() or 0

    # Total allocated budget
    budget_total = db.session.query(
        func.coalesce(func.sum(Projet.montant_budget), 0)
    ).scalar() or 0
    budget_total = int(budget_total)

    # Amount spent = sum of SORTIE actions
    montant_depense = db.session.query(
        func.coalesce(func.sum(Action.montant_transi_action), 0)
    ).filter(Action.type_action == "SORTIE").scalar() or 0
    montant_depense = int(montant_depense)

    # Budget gap (Allocated Budget - Amount Spent)
    # Strict Requirement: Green = Blue - Red
    ecart_budgetaire = budget_total - montant_depense

    # Savings (if gap is positive)
    economies = max(0, ecart_budgetaire)

    # Global execution rate based on total allocated budget
    taux_exec = taux_execution(budget_total, ecart_budgetaire)

    # Average budget per project
    budget_moyen = int(budget_total / nb_projets) if nb_projets > 0 else 0

    return jsonify({
        "ecart_budgetaire": ecart_budgetaire,
        "economies": economies,
        "taux_execution_global": taux_exec,
        "budget_moyen": budget_moyen,
        "nb_projets": nb_projets
    })
