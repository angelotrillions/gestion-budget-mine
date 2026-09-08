from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import date
from sqlalchemy import func
from database import db
from models import DemanderRessource, Activite, Depense, Action, Utilisateur
from rbac import require_role, guard_anti_negative, guard_budget_sufficient

bp = Blueprint("demandes_db", __name__)

def _uid():
    ident = get_jwt_identity()
    return ident["id"] if isinstance(ident, dict) else int(ident)

@bp.post("/<int:activite_id>")
@jwt_required()
def create_demande(activite_id):
    d = request.get_json() or {}
    print(f"[DEBUG] Received data: {d}")
    print(f"[DEBUG] type_ressource from request: {d.get('type_ressource')}")
    if not d.get("designation"):
        return jsonify(msg="designation required"), 400
    try:
        q = int(d.get("quant_prev", 0))
        pu = int(d.get("prix_unitaire_prev", 0))  # Optional, can be 0
    except (TypeError, ValueError):
        return jsonify(msg="quant/prix invalid"), 400
    if q <= 0:
        return jsonify(msg="quant_prev must be > 0"), 400
    if pu < 0:
        return jsonify(msg="prix_unitaire_prev cannot be negative"), 400

    total_prev = q * pu
    dr = DemanderRessource(
        designation=d["designation"],
        type_ressource=d.get("type_ressource", "MATERIELLE"),
        quant_prev=q,
        prix_unitaire_prev=pu,
        prix_total_prev=total_prev,
        quant_reelle=d.get("quant_reelle"),
        prix_unitaire_reelle=d.get("prix_unitaire_reelle"),
        prix_total_reel=d.get("prix_total_reel"),
        statut="PENDING",
        justification=d.get("justification"),
        workflow="PENDING",
        created_by=_uid(),
        id_activ=activite_id,
        id_ress=d.get("id_ress"),
        created_at=date.today()
    )
    db.session.add(dr)
    db.session.commit()
    return jsonify(id=dr.id_dmdRess, statut=dr.statut, total_prev=dr.prix_total_prev), 201

@bp.get("/<int:activite_id>")
@jwt_required()
def list_demandes(activite_id):
    rows = (DemanderRessource.query
            .filter_by(id_activ=activite_id)
            .order_by(DemanderRessource.id_dmdRess.desc())
            .all())
    out = []
    for r in rows:
        out.append({
            "id": r.id_dmdRess,
            "designation": r.designation,
            "type_ressource": r.type_ressource or "MATERIELLE",
            "quant_prev": r.quant_prev,
            "prix_unitaire_prev": r.prix_unitaire_prev,
            "prix_total_prev": r.prix_total_prev,
            "statut": r.statut,
            "justification": r.justification,
            "created_at": str(r.created_at) if r.created_at else None,
            "id_ress": r.id_ress,
            "created_by": r.created_by
        })
    return jsonify(out), 200

@bp.get("/one/<int:dmd_id>")
@jwt_required()
def get_one(dmd_id):
    r = DemanderRessource.query.get_or_404(dmd_id)
    return jsonify({
        "id": r.id_dmdRess,
        "designation": r.designation,
        "quant_prev": r.quant_prev,
        "prix_total_prev": r.prix_total_prev,
        "quant_reelle": r.quant_reelle,
        "prix_total_reel": r.prix_total_reel,
        "statut": r.statut,
        "justification": r.justification,
        "created_at": str(r.created_at),
        "id_activ": r.id_activ,
        "id_ress": r.id_ress
    }), 200

@bp.post("/approve/<int:dmd_id>")
@jwt_required()
@require_role('Admin', 'IT Manager', 'OPERATOR')
def approve(dmd_id):
    """
    Approve a resource request with atomic transaction.
    """
    try:
        # Step 1: Fetch request
        r = DemanderRessource.query.get_or_404(dmd_id)
        print(f"DEBUG Approve Demande {dmd_id}")

        # Step 2: Verify status (only PENDING requests can be approved)
        if r.statut != "PENDING":
            return jsonify(
                msg="Cette demande a déjà été traitée",
                statut_actuel=r.statut
            ), 400

        # Step 3: Fetch related activity
        act = db.session.get(Activite, r.id_activ)
        if not act:
            return jsonify(msg="Activité non trouvée"), 404

        # Determine amount: use prix_total_reel if present, else prix_total_prev
        montantReel = int(r.prix_total_reel or 0) or int(r.prix_total_prev or 0)

        # Step 4: Budget Guard (DISABLED by user request in Actions, applying same logic here?)
        # Default guard is currently commented out but can be re-enabled if strict budget control is needed.
        # ok, error_resp, _ = guard_budget_sufficient(act, montantReel, "SORTIE")
        # if not ok:
        #     return error_resp, status_code
        
        # Step 5: ATOMIC TRANSACTION
        # Begin nested transaction (creates savepoint for rollback)
        db.session.begin_nested()

        # 5a: Create ACTION record (type SORTIE = expenditure)
        action = Action(
            nom_action=f"Approbation Demande: {r.designation}",
            description_action=f"Resource request approved (ID: {dmd_id})",
            categorie_action="RESSOURCE",
            type_action="SORTIE",
            montant_transi_action=montantReel,
            date_action=date.today(),
            created_by=_uid(),
            id_activ=r.id_activ
        )
        db.session.add(action)
        db.session.flush()  # Get action.id_action before commit

        # 5b: AUTOMATED CALCULATION: Update budget_reel
        # We subtract montantReel because this is an expenditure (SORTIE)
        act.budget_reel = int(act.budget_reel or 0) - montantReel

        # 5c: Update request status
        r.statut = "APPROVED"
        r.workflow = "APPROVED"

        # 5d: Create DEPENSE for traceability
        dep = Depense(
            montant=montantReel,
            type_dep="RESSOURCE",
            date_dep=date.today(),
            id_activ=r.id_activ,
            id_action=action.id_action
        )
        db.session.add(dep)
        db.session.flush()
        r.id_depense = dep.id_dep

        # Commit all changes atomically
        db.session.commit()

        return jsonify(
            id=dmd_id,
            statut=r.statut,
            action_id=action.id_action,
            depense_id=dep.id_dep,
            budget_reel=int(act.budget_reel or 0),
            msg="Request approved successfully"
        ), 200

    except Exception as e:
        db.session.rollback()
        print(f"ERROR Approve Demande: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify(
            msg="Error during approval process",
            error=str(e)
        ), 500

@bp.post("/reject/<int:dmd_id>")
@jwt_required()
@require_role('Admin', 'IT Manager', 'OPERATOR')
def reject(dmd_id):
    """
    Reject a resource request.
    """
    try:
        r = DemanderRessource.query.get_or_404(dmd_id)
        print(f"DEBUG Reject Demande {dmd_id}")

        # Only PENDING requests can be rejected
        if r.statut != "PENDING":
            return jsonify(msg="Cette demande a déjà été traitée"), 400

        # Status change only (no ACTION creation, no budget modification)
        r.statut = "REJECTED"
        r.workflow = "REJECTED"

        db.session.commit()
        return jsonify(id=dmd_id, statut=r.statut, msg="Request rejected successfully"), 200
    except Exception as e:
        db.session.rollback()
        print(f"ERROR Reject Demande: {str(e)}")
        return jsonify(msg="Error during rejection process", error=str(e)), 500


@bp.put("/update/<int:dmd_id>")
@jwt_required()
def update_demande(dmd_id):
    """Update a demande - allowed for all statuses (PENDING, APPROVED, REJECTED)"""
    try:
        r = db.session.get(DemanderRessource, dmd_id)
        if not r:
            return jsonify(msg="Request not found"), 404

        d = request.get_json() or {}
        print(f"DEBUG Update Demande {dmd_id} - Payload: {d}")

        # Store old values for APPROVED demandes (for budget adjustment)
        old_montant = None
        old_prix_total = int(r.prix_total_prev or 0)

        if r.statut == "APPROVED":
            # Try to get from depense if exists
            if r.id_depense:
                dep = db.session.get(Depense, r.id_depense)
                if dep:
                    old_montant = int(dep.montant)

            # Fallback: use prix_total_prev
            if old_montant is None:
                old_montant = old_prix_total

        # Update fields
        if "designation" in d:
            r.designation = d["designation"]
        if "type_ressource" in d:
            r.type_ressource = d["type_ressource"]
        if "quant_prev" in d:
            try:
                q = int(d["quant_prev"])
                if q <= 0:
                    return jsonify(msg="quant_prev must be > 0"), 400
                r.quant_prev = q
            except (TypeError, ValueError):
                return jsonify(msg="quant_prev invalid"), 400
        if "prix_unitaire_prev" in d:
            try:
                pu = int(d["prix_unitaire_prev"])
                if pu < 0:
                    return jsonify(msg="prix_unitaire_prev cannot be negative"), 400
                r.prix_unitaire_prev = pu
            except (TypeError, ValueError):
                return jsonify(msg="prix_unitaire_prev invalid"), 400
        if "justification" in d:
            r.justification = d["justification"]

        # Recalculate total
        new_total = (r.quant_prev or 0) * (r.prix_unitaire_prev or 0)
        r.prix_total_prev = new_total

        # If APPROVED: adjust budget, expense, AND action
        if r.statut == "APPROVED" and old_montant is not None:
            act = db.session.get(Activite, r.id_activ)
            if not act:
                return jsonify(msg="Activity not found"), 404

            # Calculate difference
            diff = new_total - old_montant

            # Adjust real budget
            act.budget_reel = int(act.budget_reel or 0) - diff

            # Update associated expense
            if r.id_depense:
                dep = db.session.get(Depense, r.id_depense)
                if dep:
                    dep.montant = new_total
                    # Also find and update the associated ACTION if possible
                    if dep.id_action:
                        action = db.session.get(Action, dep.id_action)
                        if action:
                            action.montant_transi_action = new_total
                            action.nom_action = f"Approbation Demande: {r.designation}"
            else:
                # This case shouldn't happen for APPROVED normally, but for safety:
                dep = Depense(
                    montant=new_total,
                    type_dep="RESSOURCE",
                    date_dep=date.today(),
                    id_activ=r.id_activ
                )
                db.session.add(dep)
                db.session.flush()
                r.id_depense = dep.id_dep

        # If was REJECTED, reset to PENDING for resubmission
        if r.statut == "REJECTED":
            r.statut = "PENDING"
            r.workflow = "PENDING"

        db.session.commit()
        return jsonify(
            id=r.id_dmdRess,
            statut=r.statut,
            total_prev=r.prix_total_prev,
            msg="Request updated successfully"
        ), 200

    except Exception as e:
        db.session.rollback()
        print(f"ERROR Update Demande {dmd_id}: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify(msg="Error during update process", error=str(e)), 500

@bp.delete("/delete/<int:dmd_id>")
@jwt_required()
def delete_demande(dmd_id):
    """
    Delete a resource request.
    """
    r = DemanderRessource.query.get_or_404(dmd_id)

    # If APPROVED, refund the budget
    if r.statut == "APPROVED" and r.id_depense:
        try:
            # Find associated expense
            dep = Depense.query.get(r.id_depense)
            if dep:
                # Find activity
                act = Activite.query.get(r.id_activ)
                if act:
                    # Refund amount to real budget
                    act.budget_reel = int(act.budget_reel or 0) + int(dep.montant)
                # Delete expense
                db.session.delete(dep)
        except Exception as e:
            db.session.rollback()
            return jsonify(msg="Error during budget refund", error=str(e)), 500

    # Delete request (PENDING, APPROVED, or REJECTED)
    db.session.delete(r)
    db.session.commit()
    return jsonify(msg="Request deleted successfully", id=dmd_id), 200

@bp.get("/all")
@jwt_required()
def get_all_demandes():
    """
    Get all resource requests with optional status filtering.
    """
    statut_filter = request.args.get("status")

    query = db.session.query(DemanderRessource, Activite.nom_activ).outerjoin(Activite, DemanderRessource.id_activ == Activite.id_activ)
    
    if statut_filter:
        query = query.filter(DemanderRessource.statut == statut_filter.upper())

    rows = query.order_by(DemanderRessource.id_dmdRess.desc()).all()

    out = []
    for r, nom_activite in rows:
        out.append({
            "id": r.id_dmdRess,
            "designation": r.designation,
            "type_ressource": r.type_ressource or "MATERIELLE",
            "quant_prev": r.quant_prev,
            "prix_unitaire_prev": r.prix_unitaire_prev,
            "prix_total_prev": r.prix_total_prev,
            "quant_reelle": r.quant_reelle,
            "prix_unitaire_reelle": r.prix_unitaire_reelle,
            "prix_total_reel": r.prix_total_reel,
            "statut": r.statut,
            "justification": r.justification,
            "created_at": str(r.created_at) if r.created_at else None,
            "id_activ": r.id_activ,
            "nom_activite": nom_activite,
            "id_ress": r.id_ress,
            "created_by": r.created_by
        })
    return jsonify(out), 200