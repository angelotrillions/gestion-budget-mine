from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func
from datetime import date
from database import db
from models import Action, Activite, Utilisateur, Projet, Depense, DemanderRessource
from rbac import guard_anti_negative, guard_budget_sufficient

bp = Blueprint("actions", __name__)

def _uid():
    ident = get_jwt_identity()
    return ident["id"] if isinstance(ident, dict) else int(ident)

@bp.post("/<int:activite_id>")
@jwt_required()
def create_action(activite_id):
    try:
        d = request.get_json() or {}
        print(f"DEBUG Create Action - Payload: {d}")

        raw_type = (d.get("type") or "").strip().upper()
        if raw_type in ("ENTREE", "ENTRÉE", "RECETTE", "INCOME"):
            t = "ENTREE"
        elif raw_type in ("SORTIE", "DEPENSE", "DÉPENSE", "EXPENDITURE"):
            t = "SORTIE"
        else:
            t = raw_type

        if t not in ("ENTREE", "SORTIE"):
            return jsonify(msg="Le type doit être ENTREE ou SORTIE"), 400

        try:
            m = int(d.get("montant", 0))
        except (TypeError, ValueError):
            return jsonify(msg="Montant invalide"), 400

        # GUARD 1: Anti-Negative amount check
        is_valid, error_response, _ = guard_anti_negative(m, "montant")
        if not is_valid:
            return error_response

        if m <= 0:
            return jsonify(msg="Le montant doit être supérieur à 0"), 400

        act = db.session.get(Activite, activite_id)
        if not act:
            return jsonify(msg="Activité non trouvée"), 404

        # GUARD 2: Sufficient Budget (DISABLED by user request)
        # Allows all transactions even if the budget is technically insufficient.
        """
        if t == "SORTIE":
            is_valid, error_response, _ = guard_budget_sufficient(act, m, "SORTIE")
            if not is_valid:
                return error_response
        """

        # Date Parsing logic
        try:
            date_str = d.get("date")
            if date_str:
                action_date = date.fromisoformat(date_str)
            else:
                action_date = date.today()
        except Exception as e:
            print(f"DEBUG Create Action - Date Error: {e}")
            action_date = date.today()

        a = Action(
            nom_action=d.get("nom"),
            description_action=d.get("description"),
            categorie_action=d.get("categorie"),
            type_action=t,
            piece_justificative=d.get("piece"),
            montant_transi_action=m,
            date_action=action_date,
            created_by=_uid(),
            id_activ=activite_id,
        )
        db.session.add(a)
        db.session.flush() # Flush to retrieve the generated Action ID

        # If the action is a SORTIE (Expenditure), also create an entry in the DEPENSE (Expense) table
        if t == "SORTIE":
            depense = Depense(
                montant=m,
                date_dep=action_date,
                type_dep=d.get("categorie") or "AUTRE",
                id_action=a.id_action,
                id_activ=activite_id
            )
            db.session.add(depense)

        # AUTOMATED CALCULATION: Update real budget
        # Increases budget for ENTREE (Income), decreases for SORTIE (Expenditure)
        cur = int(act.budget_reel or 0)
        act.budget_reel = cur + m if t == "ENTREE" else cur - m

        db.session.commit()
        return jsonify(id=a.id_action, reel=int(act.budget_reel or 0)), 201
    except Exception as e:
        db.session.rollback()
        print(f"ERROR Create Action: {str(e)}")
        return jsonify(msg=f"Erreur interne: {str(e)}"), 500

@bp.get("/<int:activite_id>")
@jwt_required()
def list_actions(activite_id):
    type_filter = request.args.get("type")
    categorie_filter = request.args.get("categorie") or request.args.get("category")

    query = Action.query.filter_by(id_activ=activite_id)

    if type_filter:
        tf = type_filter.strip().upper()
        if tf in ("ENTREE", "ENTRÉE", "RECETTE", "INCOME"):
            query = query.filter(Action.type_action == "ENTREE")
        elif tf in ("SORTIE", "DEPENSE", "DÉPENSE", "EXPENDITURE"):
            query = query.filter(Action.type_action == "SORTIE")
        else:
            query = query.filter(Action.type_action == tf)

    if categorie_filter:
        query = query.filter(Action.categorie_action == categorie_filter.strip())

    rows = query.order_by(Action.id_action.desc()).all()
    return jsonify([{
        "id": r.id_action,
        "nom": r.nom_action,
        "description": r.description_action,
        "type": r.type_action,
        "montant": int(r.montant_transi_action or 0),
        "categorie": r.categorie_action,
        "date": str(r.date_action) if r.date_action else None,
        "piece_justificative": r.piece_justificative
    } for r in rows])

@bp.get("/stats/<int:activite_id>")
@jwt_required()
def get_action_stats(activite_id):
    """Retrieves action statistics for a specific activity"""
    # Total actions count
    total_actions = db.session.query(func.count(Action.id_action)).filter(
        Action.id_activ == activite_id
    ).scalar() or 0

    # Total income (ENTREE)
    total_entrees = db.session.query(func.sum(Action.montant_transi_action)).filter(
        Action.id_activ == activite_id,
        Action.type_action == "ENTREE"
    ).scalar() or 0

    # Total expenditure (SORTIE)
    total_sorties = db.session.query(func.sum(Action.montant_transi_action)).filter(
        Action.id_activ == activite_id,
        Action.type_action == "SORTIE"
    ).scalar() or 0

    # Net balance calculation
    solde_net = int(total_entrees) - int(total_sorties)

    # Activity and Project metadata
    activite = Activite.query.get(activite_id)
    projet = Projet.query.get(activite.id_pro) if activite else None

    return jsonify({
        "total_actions": total_actions,
        "total_entrees": int(total_entrees),
        "total_sorties": int(total_sorties),
        "solde_net": solde_net,
        "budget_previsionnel": int(activite.budget_previsionnel or 0) if activite else 0,
        "budget_reel": int(activite.budget_reel or 0) if activite else 0,
        "nom_activite": activite.nom_activ if activite else "Activité",
        "id_projet": activite.id_pro if activite else None,
        "nom_projet": projet.nom_pro if projet else "Projet"
    }), 200

@bp.get("/all")
@jwt_required()
def get_all_actions():
    """Retrieves all actions across all activities with project and user info"""
    rows = (db.session.query(Action, Activite, Utilisateur)
            .join(Activite, Action.id_activ == Activite.id_activ)
            .outerjoin(Utilisateur, Action.created_by == Utilisateur.id_ut)
            .order_by(Action.date_action.desc(), Action.id_action.desc())
            .all())

    out = []
    for action, activite, user in rows:
        out.append({
            "id": action.id_action,
            "nom": action.nom_action,
            "description": action.description_action,
            "type": action.type_action,
            "montant": int(action.montant_transi_action or 0),
            "categorie": action.categorie_action,
            "date": str(action.date_action) if action.date_action else None,
            "piece_justificative": action.piece_justificative,
            "id_activ": action.id_activ,
            "nom_activite": activite.nom_activ,
            "created_by": action.created_by,
            "utilisateur_nom": f"{user.prenom_ut} {user.nom_ut}" if user else "Système"
        })
    return jsonify(out), 200

@bp.put("/<int:action_id>")
@jwt_required()
def update_action(action_id):
    """Updates an existing action and recalculates activity budget impact"""
    try:
        action = Action.query.get_or_404(action_id)
        activite = Activite.query.get_or_404(action.id_activ)

        d = request.get_json() or {}
        print(f"DEBUG Update Action {action_id} - Payload: {d}")

        # Retrieve previous state to recalculate the budget impact
        old_type = action.type_action
        old_montant = int(action.montant_transi_action or 0)

        # Validate new type if provided
        raw_type = (d.get("type") or old_type or "").strip().upper()
        if raw_type in ("ENTREE", "ENTRÉE", "RECETTE", "INCOME"):
            new_type = "ENTREE"
        elif raw_type in ("SORTIE", "DEPENSE", "DÉPENSE", "EXPENDITURE"):
            new_type = "SORTIE"
        else:
            new_type = raw_type

        if new_type not in ("ENTREE", "SORTIE"):
            return jsonify(msg="Le type doit être ENTREE ou SORTIE"), 400

        # Validate new amount if provided
        try:
            new_montant = int(d.get("montant", old_montant))
        except (TypeError, ValueError):
            return jsonify(msg="Montant invalide"), 400

        # GUARD 1: Anti-Negative check
        is_valid, error_response, _ = guard_anti_negative(new_montant, "montant")
        if not is_valid:
            return error_response

        if new_montant <= 0:
            return jsonify(msg="Le montant doit être supérieur à 0"), 400

        # AUTOMATED RECALCULATION: Update budget_reel
        # Step 1: Revert the effect of the old action
        current_reel = int(activite.budget_reel or 0)
        if old_type == "ENTREE":
            current_reel -= old_montant
        else:  # SORTIE
            current_reel += old_montant

        # Step 2: Apply the new action logic
        new_reel = current_reel
        if new_type == "ENTREE":
            new_reel += new_montant
        else:  # SORTIE
            new_reel -= new_montant

        # Optional: Check for negative budget (DISABLED)
        # if new_reel < 0:
        #     return jsonify(msg="Budget insuffisant pour cette modification"), 400

        # Update action fields
        action.nom_action = d.get("nom", action.nom_action)
        action.description_action = d.get("description", action.description_action)
        action.categorie_action = d.get("categorie", action.categorie_action)
        action.type_action = new_type
        action.montant_transi_action = new_montant
        action.piece_justificative = d.get("piece", action.piece_justificative)

        if d.get("date"):
            try:
                action.date_action = date.fromisoformat(d["date"])
            except:
                pass

        # Apply new activity real budget
        activite.budget_reel = new_reel

        # Synchronize with the DEPENSE (Expense) table
        depense = Depense.query.filter_by(id_action=action.id_action).first()
        
        if new_type == "SORTIE":
            if depense:
                depense.montant = new_montant
                depense.date_dep = action.date_action
                depense.type_dep = action.categorie_action
            else:
                # If action changed to SORTIE, create associated expense
                depense = Depense(
                    montant=new_montant,
                    date_dep=action.date_action,
                    type_dep=action.categorie_action or "AUTRE",
                    id_action=action.id_action,
                    id_activ=activite.id_activ
                )
                db.session.add(depense)
        else:
            # If action is no longer SORTIE, remove the associated expense
            if depense:
                db.session.delete(depense)

        db.session.commit()

        return jsonify({
            "id": action.id_action,
            "reel": new_reel,
            "msg": "Action modifiée avec succès"
        }), 200
    except Exception as e:
        db.session.rollback()
        print(f"ERROR Update Action: {str(e)}")
        return jsonify(msg=f"Erreur interne: {str(e)}"), 500

@bp.delete("/<int:action_id>")
@jwt_required()
def delete_action(action_id):
    """Deletes an action and reverts its impact on the activity budget"""
    try:
        action = Action.query.get_or_404(action_id)
        activite = Activite.query.get_or_404(action.id_activ)
        print(f"DEBUG Delete Action {action_id}")

        # AUTOMATED RECALCULATION: Revert budget_reel (inverse of creation logic)
        montant = int(action.montant_transi_action or 0)
        current_reel = int(activite.budget_reel or 0)

        if action.type_action == "ENTREE":
            # Reverting income: deduct from budget
            activite.budget_reel = current_reel - montant
        else:  # SORTIE
            # Reverting expenditure: add back to budget
            activite.budget_reel = current_reel + montant
            
        # 1. Manage dependencies (DEPENSE table)
        depenses = Depense.query.filter_by(id_action=action.id_action).all()
        for dep in depenses:
            # Detach any resource requests pointing to this expense before deletion
            DemanderRessource.query.filter_by(id_depense=dep.id_dep).update({DemanderRessource.id_depense: None})
            db.session.delete(dep)
        
        # Flush to apply dependency deletions before action deletion
        db.session.flush()
        
        # 2. Final action deletion
        db.session.delete(action)
        db.session.commit()

        return jsonify({
            "msg": "Action supprimée avec succès",
            "reel": int(activite.budget_reel or 0)
        }), 200
    except Exception as e:
        db.session.rollback()
        print(f"ERROR Delete Action: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify(msg=f"Erreur lors de la suppression: {str(e)}"), 500


# ===========================================
# RESET AUTO_INCREMENT IDs for Actions
# ===========================================
@bp.post("/reset-ids")
@jwt_required()
def reset_action_ids():
    """
    Resets the AUTO_INCREMENT for the action table to 1.
    WARNING: Requires all actions to be deleted first.
    """
    try:
        # Safety check: ensure table is empty
        count_actions = db.session.query(func.count(Action.id_action)).scalar() or 0

        if count_actions > 0:
            return jsonify({
                "msg": f"ERREUR: Vous devez supprimer TOUTES les actions avant de réinitialiser les IDs! ({count_actions} action(s) restante(s))",
                "details": {
                    "actions": count_actions
                }
            }), 400

        # Execute table alteration
        db.session.execute(db.text("ALTER TABLE action AUTO_INCREMENT = 1"))
        db.session.commit()

        return jsonify({
            "msg": "✅ IDs réinitialisés avec succès! La prochaine action aura l'ID 1.",
            "success": True
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "msg": f"Erreur lors de la réinitialisation: {str(e)}"
        }), 500
