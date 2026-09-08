from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from database import db
from models import Ressource
from rbac import require_role

bp = Blueprint("ressources", __name__)

@bp.get("/")
@jwt_required()
def list_ressources():
    """
    List all resources in the catalog.

    Query Parameters:
        catalogue (optional): Filter by catalogue type (HUMAINE, MATERIELLE, FINANCIERE)

    Returns:
        200: List of resources sorted by designation
    """
    catalogue_filter = request.args.get("catalogue")

    query = Ressource.query
    if catalogue_filter:
        query = query.filter_by(catalogue=catalogue_filter.upper())

    rows = query.order_by(Ressource.designation).all()

    return jsonify([{
        "id": r.id_ress,
        "designation": r.designation,
        "description": r.description,
        "catalogue": r.catalogue,
        "unite": r.unite,
        "duree_vie_estim": r.duree_vie_estim
    } for r in rows]), 200

@bp.get("/<int:id_ress>")
@jwt_required()
def get_ressource(id_ress):
    """
    Get a single resource by ID.

    Returns:
        200: Resource details
        404: Resource not found
    """
    r = Ressource.query.get_or_404(id_ress)
    return jsonify({
        "id": r.id_ress,
        "designation": r.designation,
        "description": r.description,
        "catalogue": r.catalogue,
        "unite": r.unite,
        "duree_vie_estim": r.duree_vie_estim
    }), 200

@bp.post("/")
@jwt_required()
@require_role('Admin')
def create_ressource():
    """
    Create a new resource in the catalog.

    RBAC: Admin only

    Required fields:
        - designation (str): Resource name

    Optional fields:
        - description (str): Resource description
        - catalogue (str): HUMAINE, MATERIELLE, or FINANCIERE (default: MATERIELLE)
        - unite (str): Unit of measurement
        - duree_vie_estim (int): Estimated lifespan in months

    Returns:
        201: Resource created successfully
        400: Missing required fields
        403: Insufficient permissions (non-Admin)
    """
    d = request.get_json() or {}

    if not d.get("designation"):
        return jsonify(msg="designation required"), 400

    r = Ressource(
        designation=d["designation"],
        description=d.get("description"),
        catalogue=d.get("catalogue", "MATERIELLE"),
        unite=d.get("unite"),
        duree_vie_estim=d.get("duree_vie_estim")
    )

    db.session.add(r)
    db.session.commit()

    return jsonify({
        "id": r.id_ress,
        "designation": r.designation,
        "msg": "Resource created successfully"
    }), 201

@bp.put("/<int:id_ress>")
@jwt_required()
@require_role('Admin')
def update_ressource(id_ress):
    """
    Update an existing resource.

    RBAC: Admin only

    All fields are optional. Only provided fields will be updated.

    Returns:
        200: Resource updated successfully
        404: Resource not found
        403: Insufficient permissions (non-Admin)
    """
    r = Ressource.query.get_or_404(id_ress)
    d = request.get_json() or {}

    # Update only provided fields
    if "designation" in d:
        r.designation = d["designation"]
    if "description" in d:
        r.description = d["description"]
    if "catalogue" in d:
        r.catalogue = d["catalogue"]
    if "unite" in d:
        r.unite = d["unite"]
    if "duree_vie_estim" in d:
        r.duree_vie_estim = d["duree_vie_estim"]

    db.session.commit()

    return jsonify({
        "id": r.id_ress,
        "msg": "Resource updated successfully"
    }), 200

@bp.delete("/<int:id_ress>")
@jwt_required()
@require_role('Admin')
def delete_ressource(id_ress):
    """
    Delete a resource from the catalog.

    RBAC: Admin only

    Warning: This action is irreversible.

    Returns:
        200: Resource deleted successfully
        404: Resource not found
        403: Insufficient permissions (non-Admin)
    """
    r = Ressource.query.get_or_404(id_ress)

    db.session.delete(r)
    db.session.commit()

    return jsonify(msg="Resource deleted successfully"), 200
