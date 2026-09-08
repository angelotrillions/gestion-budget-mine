from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import or_, func
from datetime import datetime
from database import db
from models import Projet, Utilisateur, Activite, Action, DemanderRessource, Depense

bp = Blueprint("projects", __name__, url_prefix="/projects")

# ===========================================
# 1. PROJECT LISTING WITH SEARCH & FILTERING
# ===========================================
@bp.get("/")
@jwt_required()
def list_projects():
    """GET /projects?search=...&type=...&statut=..."""
    try:
        # Retrieve search parameters from query string
        search = request.args.get('search', '').strip()
        type_filter = request.args.get('type', '').strip()
        statut_filter = request.args.get('statut', '').strip()
        
        # Build base query
        query = Projet.query
        
        # 1. Multi-criteria Text Search:
        # Matches project number, name, description, or funder name.
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Projet.numero_pro.like(search_term),
                    Projet.nom_pro.like(search_term),
                    Projet.desc_pro.like(search_term),
                    Projet.nom_financeur.like(search_term)
                )
            )
        
        # 2. Project Type filtering
        if type_filter:
            query = query.filter(Projet.type_pro == type_filter)
        
        # 3. Project Status filtering
        if statut_filter:
            query = query.filter(Projet.statut_pro == statut_filter)
        
        # Sort by creation ID descending (newest first)
        query = query.order_by(Projet.id_pro.desc())
        
        # Execute query
        projects = query.all()
        
        # Format results for the frontend
        result = []
        for projet in projects:
            # Generate project number if missing (e.g., P001)
            numero_projet = projet.numero_pro or f"P{str(projet.id_pro).zfill(3)}"
            
            # AUTOMATED CALCULATION: Project Execution Rate
            # Logic: (Total Forecast - Total Remaining) / Total Forecast * 100
            activities = Activite.query.filter_by(id_pro=projet.id_pro).all()
            total_budget_prevu = sum([a.budget_previsionnel or 0 for a in activities])
            total_budget_reel = sum([a.budget_reel or 0 for a in activities])
            
            taux_execution = 0
            if total_budget_prevu > 0:
                taux_execution = round(((total_budget_prevu - total_budget_reel) / total_budget_prevu) * 100, 2)
            
            # Build project data object
            projet_data = {
                # Identifiers
                "id": projet.id_pro,
                "id_pro": projet.id_pro,
                "numero_pro": numero_projet,
                "numero": numero_projet,
                
                # Base Information
                "nom": projet.nom_pro,
                "nom_pro": projet.nom_pro,
                "description": projet.desc_pro,
                "desc_pro": projet.desc_pro,
                "type": projet.type_pro,
                "type_pro": projet.type_pro,
                "budget": int(projet.montant_budget or 0),
                "montant_budget": int(projet.montant_budget or 0),
                "statut": projet.statut_pro,
                "statut_pro": projet.statut_pro,
                "responsable": projet.responsable_nom or f"Utilisateur {projet.id_ut}",
                "responsable_nom": projet.responsable_nom,
                
                # Additional metadata
                "vision_pro": projet.vision_pro,
                "obser_pro": projet.obser_pro,
                "date_debut": projet.date_debut.strftime('%Y-%m-%d') if projet.date_debut else None,
                "date_fin": projet.date_fin.strftime('%Y-%m-%d') if projet.date_fin else None,
                "nom_financeur": projet.nom_financeur,
                "statut_dmd_finan": projet.statut_dmd_finan,
                "duree_contrat": projet.duree_contrat,
                "date_dmd": projet.date_dmd.strftime('%Y-%m-%d') if projet.date_dmd else None,
                "date_valid": projet.date_valid.strftime('%Y-%m-%d') if projet.date_valid else None,
                
                # Dynamic calculations
                "taux_execution": taux_execution
            }
            
            result.append(projet_data)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===========================================
# 2. PROJECT CREATION WITH AUTO-NUMBERING
# ===========================================
@bp.post("/")
@jwt_required()
def create_project():
    """POST /projects - Create project with automatic ID-based numbering"""
    try:
        data = request.get_json() or {}
        print(f"DEBUG: create_project payload: {data}")
        current_user_id = int(get_jwt_identity())
        
        # Validation Section I: Base Information
        nom_pro = data.get("nom_pro", "").strip()
        if not nom_pro:
            nom_pro = "Projet sans nom"
        
        desc_pro = data.get("desc_pro", "").strip()
        if not desc_pro:
            desc_pro = "Aucune description"
        
        # Assign current user as the primary responsible party
        id_ut = current_user_id
        
        responsable_nom = data.get("responsable_nom", "").strip()
        if not responsable_nom:
            # Fetch user details for the record
            user = db.session.get(Utilisateur, current_user_id)
            responsable_nom = f"{user.nom_ut} {user.prenom_ut}" if user else "Utilisateur"
        
        # Optional metadata fields
        vision_pro = data.get("vision_pro", "").strip() or None
        obser_pro = data.get("obser_pro", "").strip() or None
        statut_pro = data.get("statut_pro", "Nouveau")
        
        # Validation Section II: Schedule & Budget
        date_debut_str = data.get("date_debut")
        try:
            if date_debut_str and isinstance(date_debut_str, str):
                date_debut = datetime.strptime(date_debut_str, "%Y-%m-%d").date()
            else:
                date_debut = datetime.now().date()
        except Exception as e:
            print(f"DEBUG: Error parsing date_debut '{date_debut_str}': {e}")
            date_debut = datetime.now().date()
        
        date_fin_str = data.get("date_fin")
        try:
            if date_fin_str and isinstance(date_fin_str, str):
                date_fin = datetime.strptime(date_fin_str, "%Y-%m-%d").date()
            else:
                # Default end date: 1 year from start
                date_fin = datetime(date_debut.year + 1, date_debut.month, date_debut.day).date()
        except Exception as e:
            print(f"DEBUG: Error parsing date_fin '{date_fin_str}': {e}")
            date_fin = datetime(date_debut.year + 1, date_debut.month, date_debut.day).date()
        
        montant_budget = data.get("montant_budget", 0)
        try:
            montant_budget = int(float(montant_budget))
        except:
            montant_budget = 0
        
        # Validation Section III: Project Type
        type_pro = data.get("type_pro", "Interne")
        if type_pro not in ["Interne", "Financement"]:
            type_pro = "Interne"
        
        # Validation Section IV: Funding Details
        nom_financeur = data.get("nom_financeur", "").strip() or None
        statut_dmd_finan = data.get("statut_dmd_finan", "").strip() or None
        
        # Optional funding metadata
        duree_contrat = None
        date_dmd = None
        date_valid = None
        
        if data.get("duree_contrat"):
            try:
                duree_contrat = int(data["duree_contrat"])
            except:
                duree_contrat = None
        
        if data.get("date_dmd"):
            try:
                date_dmd = datetime.strptime(data["date_dmd"], "%Y-%m-%d").date()
            except:
                date_dmd = None
        
        if data.get("date_valid"):
            try:
                date_valid = datetime.strptime(data["date_valid"], "%Y-%m-%d").date()
            except:
                date_valid = None
        
        # Instantiate Project model
        projet = Projet(
            nom_pro=nom_pro,
            desc_pro=desc_pro,
            id_ut=id_ut,
            responsable_nom=responsable_nom,
            vision_pro=vision_pro,
            obser_pro=obser_pro,
            statut_pro=statut_pro,
            date_debut=date_debut,
            date_fin=date_fin,
            montant_budget=montant_budget,
            type_pro=type_pro,
            nom_financeur=nom_financeur,
            statut_dmd_finan=statut_dmd_finan,
            duree_contrat=duree_contrat,
            date_dmd=date_dmd,
            date_valid=date_valid
        )
        
        # Flush to generate ID without committing transaction
        db.session.add(projet)
        db.session.flush()
        
        # GENERATION LOGIC: Automatic numbering (e.g., P001)
        if not projet.numero_pro:
            projet.numero_pro = f"P{projet.id_pro:03d}"
        
        db.session.commit()
        print(f"DEBUG: Projet {projet.id_pro} créé avec succès")
        
        return jsonify({
            "message": "Projet créé avec succès",
            "id_pro": projet.id_pro,
            "numero_pro": projet.numero_pro,
            "nom_pro": projet.nom_pro,
            "type_pro": projet.type_pro
        }), 201
        
    except Exception as e:
        print(f"DEBUG: ERROR in create_project: {str(e)}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ===========================================
# 3. DÉTAILS PROJET
# ===========================================
@bp.get("/<int:id_pro>")
@jwt_required()
def get_project_details(id_pro):
    """GET /projects/<id> - Détails complet projet"""
    try:
        projet = Projet.query.get_or_404(id_pro)
        
        # Calculs supplémentaires
        activities = Activite.query.filter_by(id_pro=id_pro).all()
        total_budget_prevu = sum([a.budget_previsionnel or 0 for a in activities])
        total_budget_reel = sum([a.budget_reel or 0 for a in activities])
        
        # Calcul dépenses (actions SORTIE)
        depense_reelle = 0
        for activity in activities:
            sorties = Action.query.filter_by(id_activ=activity.id_activ, type_action="SORTIE").all()
            depense_reelle += sum([s.montant_transi_action or 0 for s in sorties])
        
        # Taux d'exécution
        taux_execution = 0
        if total_budget_prevu > 0:
            taux_execution = round(((total_budget_prevu - total_budget_reel) / total_budget_prevu) * 100, 2)
        
        # Format numéro
        numero_projet = projet.numero_pro or f"P{str(projet.id_pro).zfill(3)}"
        
        return jsonify({
            # ID et numéro
            "id": projet.id_pro,
            "id_pro": projet.id_pro,
            "numero_pro": numero_projet,
            "numero": numero_projet,
            
            # Informations
            "nom": projet.nom_pro,
            "nom_pro": projet.nom_pro,
            "description": projet.desc_pro,
            "desc_pro": projet.desc_pro,
            "type": projet.type_pro,
            "type_pro": projet.type_pro,
            "budget": int(projet.montant_budget or 0),
            "montant_budget": int(projet.montant_budget or 0),
            "statut": projet.statut_pro,
            "statut_pro": projet.statut_pro,
            "responsable": projet.responsable_nom or f"Utilisateur {projet.id_ut}",
            "responsable_nom": projet.responsable_nom,
            
            # Champs supplémentaires
            "vision_pro": projet.vision_pro,
            "obser_pro": projet.obser_pro,
            "date_debut": projet.date_debut.strftime('%Y-%m-%d') if projet.date_debut else None,
            "date_fin": projet.date_fin.strftime('%Y-%m-%d') if projet.date_fin else None,
            "nom_financeur": projet.nom_financeur,
            "statut_dmd_finan": projet.statut_dmd_finan,
            "duree_contrat": projet.duree_contrat,
            "date_dmd": projet.date_dmd.strftime('%Y-%m-%d') if projet.date_dmd else None,
            "date_valid": projet.date_valid.strftime('%Y-%m-%d') if projet.date_valid else None,
            
            # Calculs
            "taux_execution": taux_execution,
            "budget_prevu": int(total_budget_prevu),
            "budget_reel": int(total_budget_reel),
            "depense_reelle": int(depense_reelle)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===========================================
# 4. MODIFICATION PROJET
# ===========================================
@bp.put("/<int:id_pro>")
@jwt_required()
def update_project(id_pro):
    """PUT /projects/<id> - Modifier projet"""
    try:
        projet = Projet.query.get_or_404(id_pro)
        data = request.get_json() or {}
        
        # Mise à jour champs
        if "nom_pro" in data:
            projet.nom_pro = (data["nom_pro"] or "").strip()
        
        if "desc_pro" in data:
            projet.desc_pro = (data["desc_pro"] or "").strip()
        
        if "responsable_nom" in data:
            responsable_nom = (data["responsable_nom"] or "").strip()
            projet.responsable_nom = responsable_nom if responsable_nom else None
        
        if "vision_pro" in data:
            vision_pro = (data["vision_pro"] or "").strip()
            projet.vision_pro = vision_pro if vision_pro else None
        
        if "obser_pro" in data:
            obser_pro = (data["obser_pro"] or "").strip()
            projet.obser_pro = obser_pro if obser_pro else None
        
        if "statut_pro" in data:
            projet.statut_pro = data["statut_pro"]
        
        if "date_debut" in data and data["date_debut"] is not None:
            try:
                projet.date_debut = datetime.strptime(data["date_debut"], "%Y-%m-%d").date() if data["date_debut"] else None
            except ValueError:
                projet.date_debut = None # Handle invalid date string as None
        elif "date_debut" in data and data["date_debut"] is None:
            projet.date_debut = None
        
        if "date_fin" in data and data["date_fin"] is not None:
            try:
                projet.date_fin = datetime.strptime(data["date_fin"], "%Y-%m-%d").date() if data["date_fin"] else None
            except ValueError:
                projet.date_fin = None # Handle invalid date string as None
        elif "date_fin" in data and data["date_fin"] is None:
            projet.date_fin = None
        
        if "montant_budget" in data:
            try:
                projet.montant_budget = int(data["montant_budget"]) if data["montant_budget"] is not None else 0
            except (ValueError, TypeError):
                projet.montant_budget = 0
        
        if "type_pro" in data:
            type_pro = data["type_pro"]
            if type_pro in ["Interne", "Financement"]:
                projet.type_pro = type_pro
        
        if "nom_financeur" in data:
            nom_financeur = (data["nom_financeur"] or "").strip()
            projet.nom_financeur = nom_financeur if nom_financeur else None
        
        if "statut_dmd_finan" in data:
            statut = (data["statut_dmd_finan"] or "").strip()
            projet.statut_dmd_finan = statut if statut else None
        
        if "duree_contrat" in data:
            try:
                projet.duree_contrat = int(data["duree_contrat"]) if data["duree_contrat"] is not None else None
            except (ValueError, TypeError):
                projet.duree_contrat = None
        
        if "date_dmd" in data and data["date_dmd"] is not None:
            try:
                projet.date_dmd = datetime.strptime(data["date_dmd"], "%Y-%m-%d").date() if data["date_dmd"] else None
            except ValueError:
                projet.date_dmd = None # Handle invalid date string as None
        elif "date_dmd" in data and data["date_dmd"] is None:
            projet.date_dmd = None
        
        if "date_valid" in data and data["date_valid"] is not None:
            try:
                projet.date_valid = datetime.strptime(data["date_valid"], "%Y-%m-%d").date() if data["date_valid"] else None
            except ValueError:
                projet.date_valid = None # Handle invalid date string as None
        elif "date_valid" in data and data["date_valid"] is None:
            projet.date_valid = None
        
        db.session.commit()
        
        return jsonify({
            "message": "Projet mis à jour avec succès",
            "id_pro": projet.id_pro,
            "numero_pro": projet.numero_pro,
            "nom_pro": projet.nom_pro
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ===========================================
# 5. SUPPRESSION PROJET
# ===========================================
@bp.delete("/<int:id_pro>")
@jwt_required()
def delete_project(id_pro):
    """DELETE /projects/<id> - Supprimer projet"""
    try:
        projet = Projet.query.get_or_404(id_pro)
        
        # Supprimer en cascade
        activities = Activite.query.filter_by(id_pro=id_pro).all()
        
        for activity in activities:
            # Supprimer demandes ressources
            DemanderRessource.query.filter_by(id_activ=activity.id_activ).delete()
            
            # Supprimer dépenses
            Depense.query.filter_by(id_activ=activity.id_activ).delete()
            
            # Supprimer actions
            Action.query.filter_by(id_activ=activity.id_activ).delete()
            
            # Supprimer activité
            db.session.delete(activity)
        
        # Supprimer projet
        db.session.delete(projet)
        db.session.commit()
        
        return jsonify({
            "message": "Projet supprimé avec succès",
            "id_pro": id_pro
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ===========================================
# 6. STATISTIQUES
# ===========================================
@bp.get("/stats")
@jwt_required()
def get_stats():
    """GET /projects/stats - Statistiques globales"""
    try:
        # Budget total
        total_budget = db.session.query(
            func.coalesce(func.sum(Projet.montant_budget), 0)
        ).scalar() or 0
        
        # Projets EN_COURS
        projects_en_cours = db.session.query(
            func.count(Projet.id_pro)
        ).filter(Projet.statut_pro == "EN_COURS").scalar() or 0
        
        # Total projets
        total_projects = db.session.query(
            func.count(Projet.id_pro)
        ).scalar() or 0
        
        return jsonify({
            "total_budget": int(total_budget),
            "projects_en_cours": projects_en_cours,
            "total_projects": total_projects
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===========================================
# 7. ACTIVITÉS DU PROJET
# ===========================================
@bp.get("/<int:id_pro>/activities")
@jwt_required()
def get_project_activities(id_pro):
    """GET /projects/<id>/activities - Activités du projet"""
    try:
        activities = Activite.query.filter_by(id_pro=id_pro).all()
        
        result = []
        for activity in activities:
            # Calcul progression
            budget = int(activity.budget_previsionnel or 0)
            restant = int(activity.budget_reel or 0)
            depense = budget - restant
            progression = 0
            if budget > 0:
                progression = round((depense / budget) * 100, 2)
            
            result.append({
                "id_act": activity.id_activ,
                "nom_act": activity.nom_activ,
                "budget": budget,
                "statut": activity.statut_activ,
                "progression": progression
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===========================================
# 8. INITIALISATION NUMÉROS EXISTANTS
# ===========================================
@bp.post("/init-numeros")
@jwt_required()
def init_project_numbers():
    """POST /projects/init-numeros - Initialiser numéros projets existants"""
    try:
        # Vérifier si admin
        current_user_id = int(get_jwt_identity())
        user = Utilisateur.query.get(current_user_id)
        if not user:
            return jsonify({'error': 'Utilisateur non trouvé'}), 401
        
        # Récupérer projets sans numéro
        projets = Projet.query.filter(Projet.numero_pro.is_(None)).all()
        
        updated_count = 0
        for projet in projets:
            projet.numero_pro = f"P{projet.id_pro:03d}"
            updated_count += 1
        
        db.session.commit()
        
        return jsonify({
            "message": f"{updated_count} projets mis à jour",
            "updated_count": updated_count
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500