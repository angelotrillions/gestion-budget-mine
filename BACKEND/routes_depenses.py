from datetime import date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from database import db
from models import Depense, Activite, Action

bp = Blueprint("depenses", __name__)

# ------------------------------------------------------------------ #
#  Normalise les noms de type (français / anglais) → ENTREE / SORTIE  #
# ------------------------------------------------------------------ #
def _normalize_type(raw):
    t = (raw or "").strip().upper()
    if t in ("ENTREE", "ENTRÉE", "RECETTE", "INCOME"):
        return "ENTREE"
    if t in ("SORTIE", "DEPENSE", "DÉPENSE", "EXPENDITURE"):
        return "SORTIE"
    return t  # laissé tel quel si inconnu

# ------------------------------------------------------------------ #
#  GET /depenses/<activite_id>                                         #
#  Paramètres optionnels : ?type=SORTIE&categorie=Formation            #
# ------------------------------------------------------------------ #
@bp.get("/<int:activite_id>")
@jwt_required()
def list_depenses(activite_id):
    type_filter     = request.args.get("type")
    categorie_filter = request.args.get("categorie") or request.args.get("category")

    # Jointure Depense → Action pour récupérer la catégorie
    query = (
        db.session.query(Depense, Action)
        .outerjoin(Action, Depense.id_action == Action.id_action)
        .filter(Depense.id_activ == activite_id)
    )

    if type_filter:
        tf = _normalize_type(type_filter)
        # type_dep stocke la catégorie (ex: "Formation") ;
        # type_action stocke "ENTREE" / "SORTIE"
        if tf in ("ENTREE", "SORTIE"):
            query = query.filter(Action.type_action == tf)
        else:
            # filtrage sur le champ type_dep de la dépense
            query = query.filter(Depense.type_dep == type_filter.strip())

    if categorie_filter:
        query = query.filter(Depense.type_dep == categorie_filter.strip())

    rows = query.order_by(Depense.date_dep.desc(), Depense.id_dep.desc()).all()

    result = []
    for dep, action in rows:
        result.append({
            "id":         dep.id_dep,
            "montant":    int(dep.montant or 0),
            "date":       str(dep.date_dep) if dep.date_dep else None,
            "type":       dep.type_dep,
            "categorie":  dep.type_dep,           # type_dep = catégorie saisie
            "type_action": action.type_action if action else None,
            "nom_action":  action.nom_action if action else None,
            "id_action":  dep.id_action,
            "id_activ":   dep.id_activ,
        })

    return jsonify(result), 200

# ------------------------------------------------------------------ #
#  GET /depenses/categories/<activite_id>                              #
#  Retourne toutes les catégories distinctes pour cet activité         #
# ------------------------------------------------------------------ #
@bp.get("/categories/<int:activite_id>")
@jwt_required()
def list_categories(activite_id):
    rows = (
        db.session.query(Depense.type_dep)
        .filter(Depense.id_activ == activite_id, Depense.type_dep.isnot(None))
        .distinct()
        .all()
    )
    categories = sorted([r[0] for r in rows if r[0] and r[0].strip()])
    return jsonify(categories), 200

# ------------------------------------------------------------------ #
#  POST /depenses/<activite_id>  – création directe d'une dépense     #
# ------------------------------------------------------------------ #
@bp.post("/<int:activite_id>")
@jwt_required()
def create_depense(activite_id):
    d = request.get_json() or {}
    if not d.get("montant"):
        return jsonify(msg="Montant requis"), 400
    m = int(d["montant"])
    if m <= 0:
        return jsonify(msg="Le montant doit être supérieur à 0"), 400

    act = Activite.query.get_or_404(activite_id)

    # anti-negatif (optional)
    if int(act.budget_reel or 0) - m < 0:
        return jsonify(msg="Budget insuffisant"), 400

    dep = Depense(
        montant=m,
        type_dep=d.get("type", "AUTRE"),
        date_dep=date.fromisoformat(d["date"]) if d.get("date") else date.today(),
        id_activ=activite_id,
        id_action=d.get("id_action")
    )
    db.session.add(dep)

    # Mise à jour du budget réel
    act.budget_reel = int(act.budget_reel or 0) - m

    db.session.commit()
    return jsonify(id=dep.id_dep, reel=int(act.budget_reel or 0)), 201
