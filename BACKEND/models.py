from werkzeug.security import generate_password_hash, check_password_hash
from database import db
from datetime import datetime
from sqlalchemy import func, or_

# CREATE USER DATABASE 
class Utilisateur(db.Model):
    __tablename__ = "utilisateur"
    id_ut = db.Column(db.Integer, primary_key=True)
    nom_ut = db.Column(db.String(80), nullable=False)
    prenom_ut = db.Column(db.String(80), nullable=False)
    email_ut = db.Column(db.String(120), unique=True, nullable=False, index=True)
    mot_de_pass = db.Column(db.String(255), nullable=False)
    avatar_url = db.Column(db.String(255), nullable=True)

    def set_password(self, raw):
        self.mot_de_pass = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.mot_de_pass, raw)

# CREATE ROLE DATABASE
class Role(db.Model):
    __tablename__ = "role"
    id_role = db.Column(db.Integer, primary_key=True)
    nom_role = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(255))
    id_ut = db.Column(db.Integer, db.ForeignKey("utilisateur.id_ut"), nullable=False)

class Financeur(db.Model):
    __tablename__ = "financeur"
    id_financeur = db.Column(db.Integer, primary_key=True)
    nom_financeur = db.Column(db.String(120), nullable=False)
    type_financeur = db.Column(db.String(50))

class Projet(db.Model):
    __tablename__ = "projet"
    id_pro = db.Column(db.Integer, primary_key=True)

    # Section I: Base Information
    numero_pro = db.Column(db.String(10), unique=True, nullable=True)
    nom_pro = db.Column(db.String(120), nullable=False, index=True)
    desc_pro = db.Column(db.Text, nullable=False)
    id_ut = db.Column(db.Integer, db.ForeignKey("utilisateur.id_ut"), nullable=False)
    vision_pro = db.Column(db.Text, nullable=True)
    obser_pro = db.Column(db.Text, nullable=True)
    statut_pro = db.Column(db.String(30), default="Nouveau", nullable=False, index=True)

    # Section II: Timing & Finance
    date_debut = db.Column(db.Date, nullable=False)
    date_fin = db.Column(db.Date, nullable=False)
    montant_budget = db.Column(db.BigInteger, nullable=False, default=0)

    # Section III: Project Type
    type_pro = db.Column(db.String(50), nullable=False, index=True)  # "Interne" ou "Financement"

    # Section IV: Financing Details (Conditional)
    nom_financeur = db.Column(db.String(120), nullable=True)
    statut_dmd_finan = db.Column(db.String(30), nullable=True)
    duree_contrat = db.Column(db.Integer, nullable=True)
    date_dmd = db.Column(db.Date, nullable=True)
    date_valid = db.Column(db.Date, nullable=True)

    # Legacy fields & Meta
    responsable_nom = db.Column(db.String(120), nullable=True)
    id_financeur = db.Column(db.Integer, db.ForeignKey("financeur.id_financeur"), nullable=True)
    taux_execution = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    activities = db.relationship('Activite', backref='projet', lazy=True, cascade='all, delete-orphan')
    utilisateur = db.relationship('Utilisateur', backref='projets')

    def to_dict(self):
        """Serialize project to dict for API response - matches frontend expectations"""
        return {
            'id': self.id_pro,
            'numero_pro': self.numero_pro,
            'numero': self.numero_pro,  # Alias for frontend
            'nom': self.nom_pro,
            'nom_pro': self.nom_pro,
            'description': self.desc_pro,
            'desc_pro': self.desc_pro,
            'responsable': self.responsable_nom or self.utilisateur.nom_ut if self.utilisateur else '',
            'responsable_nom': self.responsable_nom or self.utilisateur.nom_ut if self.utilisateur else '',
            'vision_pro': self.vision_pro,
            'obser_pro': self.obser_pro,
            'statut': self.statut_pro,
            'statut_pro': self.statut_pro,
            'date_debut': self.date_debut.isoformat() if self.date_debut else None,
            'date_fin': self.date_fin.isoformat() if self.date_fin else None,
            'budget': self.montant_budget,
            'montant_budget': self.montant_budget,
            'type': self.type_pro,
            'type_pro': self.type_pro,
            'nom_financeur': self.nom_financeur,
            'statut_dmd_finan': self.statut_dmd_finan,
            'duree_contrat': self.duree_contrat,
            'date_dmd': self.date_dmd.isoformat() if self.date_dmd else None,
            'date_valid': self.date_valid.isoformat() if self.date_valid else None,
            'taux_execution': self.taux_execution,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def get_filtered_projects(user_id=None, search_query=None, type_filter=None, statut_filter=None):
        """
        Get projects with filtering and search
        Frontend sends: search, type, statut as query params
        """
        query = Projet.query
        
        # Filter by user if provided
        if user_id:
            query = query.filter_by(id_ut=user_id)
        
        # Search in numero_pro OR nom_pro (numero or name)
        if search_query:
            search_term = f"%{search_query}%"
            query = query.filter(
                or_(
                    Projet.numero_pro.ilike(search_term),
                    Projet.nom_pro.ilike(search_term)
                )
            )
        
        # Filter by type (Interne, Financement)
        if type_filter:
            query = query.filter_by(type_pro=type_filter)
        
        # Filter by statut (Nouveau, EN_COURS, Terminé, Suspendu)
        if statut_filter:
            query = query.filter_by(statut_pro=statut_filter)
        
        return query.order_by(Projet.created_at.desc()).all()

    @staticmethod
    def get_stats(user_id=None):
        """
        Get statistics for dashboard
        Returns: total_projects, total_budget, projects_en_cours
        """
        query = Projet.query
        
        if user_id:
            query = query.filter_by(id_ut=user_id)
        
        total_projects = query.count()
        total_budget = db.session.query(func.sum(Projet.montant_budget)).filter(
            Projet.id_ut == user_id if user_id else True
        ).scalar() or 0
        
        projects_en_cours = query.filter_by(statut_pro='EN_COURS').count()
        
        return {
            'total_projects': total_projects,
            'total_budget': int(total_budget),
            'projects_en_cours': projects_en_cours
        }

class Activite(db.Model):
    __tablename__ = "activite"
    id_activ = db.Column(db.Integer, primary_key=True)
    nom_activ = db.Column(db.String(120), nullable=False)
    descrip_activ = db.Column(db.Text)
    observat_activ = db.Column(db.Text)
    date_debut_activ = db.Column(db.Date)
    date_fin_activ = db.Column(db.Date)
    statut_activ = db.Column(db.String(30), default="EN_COURS")
    budget_previsionnel = db.Column(db.BigInteger, default=0)
    budget_reel = db.Column(db.BigInteger, default=0)
    id_pro = db.Column(db.Integer, db.ForeignKey("projet.id_pro"), nullable=False)

class Action(db.Model):
    __tablename__ = "action"
    id_action = db.Column(db.Integer, primary_key=True)
    nom_action = db.Column(db.String(120))
    description_action = db.Column(db.Text)
    categorie_action = db.Column(db.String(80))
    type_action = db.Column(db.String(10), nullable=False)  # ENTREE | SORTIE
    piece_justificative = db.Column(db.String(255))
    montant_transi_action = db.Column(db.BigInteger, nullable=False)
    date_action = db.Column(db.Date)
    created_by = db.Column(db.Integer, db.ForeignKey("utilisateur.id_ut"), nullable=True)
    id_activ = db.Column(db.Integer, db.ForeignKey("activite.id_activ"), nullable=False)
    
class Depense(db.Model):
    __tablename__ = "depense"
    id_dep = db.Column(db.Integer, primary_key=True)
    montant = db.Column(db.BigInteger, nullable=False)
    date_dep = db.Column(db.Date)
    type_dep = db.Column(db.String(30))  # ex: ACHAT, SERVICE, AUTRE
    id_action = db.Column(db.Integer, db.ForeignKey("action.id_action"), nullable=True)
    id_activ = db.Column(db.Integer, db.ForeignKey("activite.id_activ"), nullable=False)

class Ressource(db.Model):
    __tablename__ = "ressource"
    id_ress = db.Column(db.Integer, primary_key=True)
    designation = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    catalogue = db.Column(db.String(100), nullable=True)  # HUMAINE / MATERIELLE / FINANCIERE
    unite = db.Column(db.String(50), nullable=True)
    duree_vie_estim = db.Column(db.Integer, nullable=True)

class DemanderRessource(db.Model):
    __tablename__ = "demanderessource"
    id_dmdRess = db.Column(db.Integer, primary_key=True)
    designation = db.Column(db.String(255), nullable=False)
    type_ressource = db.Column(db.String(32), nullable=True, default="MATERIELLE")
    quant_prev = db.Column(db.Integer, nullable=False, default=0)
    prix_unitaire_prev = db.Column(db.Integer, nullable=False, default=0)
    prix_total_prev = db.Column(db.Integer, nullable=False, default=0)
    quant_reelle = db.Column(db.Integer, nullable=True)
    prix_unitaire_reelle = db.Column(db.Integer, nullable=True)
    prix_total_reel = db.Column(db.Integer, nullable=True)
    statut = db.Column(db.String(32), nullable=False, default="PENDING")
    justification = db.Column(db.Text, nullable=True)
    workflow = db.Column(db.String(32), nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey("utilisateur.id_ut"), nullable=True)
    id_activ = db.Column(db.Integer, db.ForeignKey("activite.id_activ"), nullable=False)
    id_ress = db.Column(db.Integer, db.ForeignKey("ressource.id_ress"), nullable=True)
    created_at = db.Column(db.Date, nullable=True)
    id_depense = db.Column(db.Integer, db.ForeignKey("depense.id_dep"), nullable=True)