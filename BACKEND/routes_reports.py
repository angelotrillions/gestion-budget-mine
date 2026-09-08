from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from database import db
from models import Projet, Activite, DemanderRessource, Action
from datetime import datetime

bp = Blueprint("reports", __name__)

def pct(x, y):
    """Calculates the percentage of x relative to y"""
    try:
        return round((x / y) * 100, 2) if y else 0.0
    except Exception:
        return 0.0

def taux_execution(budget_previsionnel, budget_reel):
    """
    DEPRECATED: Old incorrect logic.
    Use taux_execution_correct() or taux_execution_v2() instead.
    """
    try:
        if not budget_previsionnel or budget_previsionnel == 0:
            return 0.0
        budget_depense = budget_previsionnel - budget_reel
        return round((budget_depense / budget_previsionnel) * 100, 2)
    except Exception:
        return 0.0

def taux_execution_correct(budget_reel, depense_sortie):
    """
    Calculates the CORRECT execution rate (percentage of the budget spent).

    CORRECT LOGIC for budget management:
    - budget_reel: current remaining budget in activities
    - depense_sortie: real sum of SORTIE (Expenditure) actions
    - budget_initial: what was available at the start = budget_reel + depense_sortie
    - rate: (depense_sortie / budget_initial) * 100

    Example:
    - Initial Budget: 1,000,000 Ar
    - Spent (SORTIE): 700,000 Ar
    - Remaining: 300,000 Ar
    - Rate = (700,000 / 1,000,000) * 100 = 70%
    """
    try:
        budget_initial = budget_reel + depense_sortie
        if budget_initial == 0:
            return 0.0
        taux = (depense_sortie / budget_initial) * 100
        # Limit between 0% and 100%
        taux = max(0.0, min(100.0, taux))
        return round(taux, 2)
    except Exception:
        return 0.0


def taux_execution_v2(budget_reel, budget_previsionnel):
    """
    REPORTING V2: Execution Rate calculation for detailed reports.

    Formula: (Real Budget / Forecast Budget) * 100

    Args:
        budget_reel: Real budget calculated via SUM(ACTION.montant) WHERE type='SORTIE'
        budget_previsionnel: Forecast budget of the activity

    Returns:
        float: Execution rate between 0.0 and 100.0

    Guards:
        - Division by zero: returns 0.0 if budget_previsionnel = 0
        - Anti-Negative: ensures rate >= 0
    """
    try:
        if budget_previsionnel == 0:
            return 0.0

        taux = (budget_reel / budget_previsionnel) * 100

        # GUARD: Anti-Negative - the rate cannot be negative
        taux = max(0.0, taux)

        return round(taux, 2)
    except (TypeError, ValueError, ZeroDivisionError):
        return 0.0


def ecart_budgetaire(budget_previsionnel, budget_reel):
    """
    REPORTING V2: Budget Gap (Variance)

    Formula: Forecast Budget - Real Budget

    Args:
        budget_previsionnel: Planned budget for the activity
        budget_reel: Actually spent budget (SUM SORTIE)

    Returns:
        int: Budget gap (positive = under-spend, negative = over-spend)
    """
    try:
        return int(budget_previsionnel - budget_reel)
    except (TypeError, ValueError):
        return 0

@bp.get("/dashboard")
@jwt_required()
def dashboard():
    """
    Endpoint for global dashboard statistics.
    Returns:
    - statistics: global metrics (budget, counts, execution rates)
    - status_distribution: number of projects per status
    - top_projects: Top 5 projects by budget
    """
    # Total count of projects
    nb_projets = db.session.query(func.count(Projet.id_pro)).scalar() or 0

    # Total allocated budget (sum of budgets for all projects)
    budget_alloue = db.session.query(
        func.coalesce(func.sum(Projet.montant_budget), 0)
    ).scalar() or 0

    # Total count of activities
    nb_activites = db.session.query(func.count(Activite.id_activ)).scalar() or 0

    # Total forecast budget and total remaining real budget
    totals = db.session.query(
        func.coalesce(func.sum(Activite.budget_previsionnel), 0),
        func.coalesce(func.sum(Activite.budget_reel), 0)
    ).one()

    budget_previsionnel = int(totals[0] or 0)
    budget_reel_restant = int(totals[1] or 0)
    montant_depense = budget_previsionnel - budget_reel_restant
    ecart = montant_depense  # variance = amount spent

    # Overall execution rate
    taux_exec = taux_execution(budget_previsionnel, budget_reel_restant)

    # Number of pending requests
    nb_demandes_attente = db.session.query(
        func.count(DemanderRessource.id_dmdRess)
    ).filter(DemanderRessource.statut == "PENDING").scalar() or 0

    # Project distribution by status
    statuts = db.session.query(
        Projet.statut_pro,
        func.count(Projet.id_pro)
    ).group_by(Projet.statut_pro).all()

    repartition_statuts = {statut: count for statut, count in statuts}

    # Top 5 Projects logic:
    # Query picks the ID, Name, Budget, and Status.
    # Sorting: Ordered by Projet.montant_budget in DESCENDING order.
    # Limit: Restricted to exactly the Top 5 projects.
    top_projets = db.session.query(
        Projet.id_pro,
        Projet.nom_pro,
        Projet.montant_budget,
        Projet.statut_pro
    ).order_by(Projet.montant_budget.desc()).limit(5).all()

    top_projets_list = [{
        "id": p.id_pro,
        "nom": p.nom_pro,
        "budget": int(p.montant_budget or 0),
        "statut": p.statut_pro
    } for p in top_projets]

    return jsonify({
        "statistiques": {
            "nb_projets": nb_projets,
            "budget_alloue": int(budget_alloue),
            "budget_previsionnel": budget_previsionnel,
            "budget_reel_restant": budget_reel_restant,
            "montant_depense": montant_depense,
            "taux_execution": taux_exec,
            "ecart": ecart,
            "nb_activites": nb_activites,
            "nb_demandes_attente": nb_demandes_attente
        },
        "repartition_statuts": repartition_statuts,
        "top_projets": top_projets_list
    })

@bp.get("/overview")
@jwt_required()
def overview():
    """
    REPORTING V2: Global overview of all projects

    Global Calculations:
        - Total Planned Budget: SUM(PROJET.montant_budget)
        - Total Real Expenditure: SUM(ACTION.montant) WHERE type='SORTIE'
        - Global Remaining Balance: Total Planned Budget - Total Real Expenditure
        - Global Execution Rate: (Total Expenditure / Total Planned Budget) * 100

    Project Details:
        - Forecast Budget: SUM(ACTIVITE.budget_previsionnel)
        - Real Budget: SUM(ACTION.montant) WHERE type='SORTIE'
        - Execution Rate: (Real Budget / Forecast Budget) * 100
        - Budget Gap: Forecast Budget - Real Budget

    Guards:
        - Division by zero
        - Anti-Negative rate logic
    """
    # GLOBAL CALCULATION: Total Forecast Budget (sum of all projects)
    budget_total_prevu = db.session.query(
        func.coalesce(func.sum(Projet.montant_budget), 0)
    ).scalar() or 0
    budget_total_prevu = int(budget_total_prevu)

    # GLOBAL CALCULATION: Total Real Expenditure (all SORTIE actions)
    depense_totale_reelle = db.session.query(
        func.coalesce(func.sum(Action.montant_transi_action), 0)
    ).filter(Action.type_action == "SORTIE").scalar() or 0
    depense_totale_reelle = int(depense_totale_reelle)

    # GLOBAL CALCULATION: Global Remaining Balance
    solde_restant_global = budget_total_prevu - depense_totale_reelle

    # GLOBAL CALCULATION: Global Execution Rate (with safety guard)
    taux_execution_global = taux_execution_v2(depense_totale_reelle, budget_total_prevu)

    # Retrieve per-project details
    rows = (db.session.query(
        Projet.id_pro, Projet.nom_pro,
        func.coalesce(func.sum(Activite.budget_previsionnel), 0).label("prev"),
        func.coalesce(func.sum(Activite.budget_reel), 0).label("reel"),
        Projet.montant_budget
    ).outerjoin(Activite, Activite.id_pro == Projet.id_pro)
     .group_by(Projet.id_pro, Projet.nom_pro, Projet.montant_budget)
     .order_by(Projet.id_pro.desc())
     .all())

    projets_list = []
    for r in rows:
        prev = int(r.prev or 0)
        budget_projet = int(r.montant_budget or 0)

        # CALCULATION: Real Budget of the Project (SUM SORTIE)
        depense = db.session.query(
            func.coalesce(func.sum(Action.montant_transi_action), 0)
        ).join(Activite, Activite.id_activ == Action.id_activ)\
         .filter(Activite.id_pro == r.id_pro, Action.type_action == "SORTIE")\
         .scalar() or 0
        depense = int(depense)

        # CALCULATION: Project Execution Rate (with guard)
        taux = taux_execution_v2(depense, prev)

        # CALCULATION: Project Budget Gap
        ecart = ecart_budgetaire(prev, depense)

        projets_list.append({
            "id": r.id_pro,
            "nom": r.nom_pro,
            "budget_projet": budget_projet,
            "budget_previsionnel": prev,
            "budget_reel": depense,
            "taux_execution": taux,
            "ecart_budgetaire": ecart
        })

    return jsonify({
        "global": {
            "budget_total_prevu": budget_total_prevu,
            "depense_totale_reelle": depense_totale_reelle,
            "solde_restant_global": solde_restant_global,
            "taux_execution_global": taux_execution_global
        },
        "projets": projets_list
    })

@bp.get("/project/<int:projet_id>")
@jwt_required()
def project_report(projet_id):
    """
    REPORTING V2: Detailed project report with date filtering

    Query Parameters:
        start_date (optional): Start date in YYYY-MM-DD format
        end_date (optional): End date in YYYY-MM-DD format

    Calculations per activity:
        - Real Budget: SUM(ACTION.montant) WHERE type='SORTIE' AND date BETWEEN start/end
        - Execution Rate: (Real Budget / Forecast Budget) * 100
        - Budget Gap: Forecast Budget - Real Budget

    Guards:
        - Division by zero on Execution Rate
        - Anti-Negative rate logic
        - Date validation
    """
    # Retrieve project
    p = db.session.get(Projet, projet_id)
    if not p:
        return jsonify(msg="Projet non trouvé"), 404

    # GUARD: Retrieve and validate date parameters
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')

    start_date = None
    end_date = None

    try:
        if start_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        if end_date_str:
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d')

        # Validation: start_date <= end_date
        if start_date and end_date and start_date > end_date:
            return jsonify(
                msg="❌ Date de début doit être antérieure à la date de fin",
                error="INVALID_DATE_RANGE"
            ), 400

    except ValueError as e:
        return jsonify(
            msg="❌ Format de date invalide. Utilisez YYYY-MM-DD",
            error="INVALID_DATE_FORMAT",
            details=str(e)
        ), 400

    # Retrieve project totals (total forecast budget)
    totals = db.session.query(
        func.coalesce(func.sum(Activite.budget_previsionnel), 0),
        func.coalesce(func.sum(Activite.budget_reel), 0)
    ).filter(Activite.id_pro == projet_id).one()

    prev_total = int(totals[0] or 0)

    # CALCULATION: Total Real Budget of the Project with date filtering
    query_depense_total = db.session.query(
        func.coalesce(func.sum(Action.montant_transi_action), 0)
    ).join(Activite, Activite.id_activ == Action.id_activ)\
     .filter(Activite.id_pro == projet_id, Action.type_action == "SORTIE")

    # Apply date filtering if provided
    if start_date:
        query_depense_total = query_depense_total.filter(Action.date_action >= start_date)
    if end_date:
        query_depense_total = query_depense_total.filter(Action.date_action <= end_date)

    depense_total = int(query_depense_total.scalar() or 0)

    # Retrieve project activities
    acts = (db.session.query(
                Activite.id_activ,
                Activite.nom_activ,
                Activite.budget_previsionnel,
                Activite.budget_reel,
                Activite.statut_activ)
            .filter(Activite.id_pro == projet_id)
            .order_by(Activite.id_activ.desc())
            .all())

    # CALCULATION: Activity details
    activities_list = []
    for a in acts:
        # Activity Real Budget (SUM SORTIE with date filtering)
        query_depense = db.session.query(
            func.coalesce(func.sum(Action.montant_transi_action), 0)
        ).filter(Action.id_activ == a.id_activ, Action.type_action == "SORTIE")

        # Apply date filtering if provided
        if start_date:
            query_depense = query_depense.filter(Action.date_action >= start_date)
        if end_date:
            query_depense = query_depense.filter(Action.date_action <= end_date)

        budget_reel_activite = int(query_depense.scalar() or 0)
        budget_prev_activite = int(a.budget_previsionnel or 0)

        # CALCULATION: Execution Rate V2 (with guards)
        taux = taux_execution_v2(budget_reel_activite, budget_prev_activite)

        # CALCULATION: Budget Gap
        ecart = ecart_budgetaire(budget_prev_activite, budget_reel_activite)

        # Retrieve supporting documents for this activity
        # Only 'SORTIE' (expenditure) actions are considered as having relevant financial justification.
        actions_with_justifications = db.session.query(Action.piece_justificative)\
            .filter(
                Action.id_activ == a.id_activ,
                Action.type_action == "SORTIE",
                Action.piece_justificative.isnot(None),
                Action.piece_justificative != ""
            )
        # Apply date filtering if provided
        if start_date:
            actions_with_justifications = actions_with_justifications.filter(Action.date_action >= start_date)
        if end_date:
            actions_with_justifications = actions_with_justifications.filter(Action.date_action <= end_date)
        
        justification_documents = [
            doc for (doc,) in actions_with_justifications.distinct().all()
        ]

        activities_list.append({
            "id": a.id_activ,
            "nom": a.nom_activ,
            "budget_previsionnel": budget_prev_activite,
            "budget_reel": budget_reel_activite,
            "taux_execution": taux,
            "ecart_budgetaire": ecart,
            "statut": a.statut_activ,
            "justification_documents": justification_documents # New key added
        })

    # CALCULATION: Global project rate and gap
    taux_global = taux_execution_v2(depense_total, prev_total)
    ecart_global = ecart_budgetaire(prev_total, depense_total)

    return jsonify({
        "projet": {
            "id": p.id_pro,
            "nom": p.nom_pro,
            "budget": int(p.montant_budget or 0)
        },
        "periode": {
            "start_date": start_date_str,
            "end_date": end_date_str
        },
        "totaux": {
            "budget_previsionnel": prev_total,
            "budget_reel": depense_total,
            "taux_execution": taux_global,
            "ecart_budgetaire": ecart_global
        },
        "activities": activities_list
    })
