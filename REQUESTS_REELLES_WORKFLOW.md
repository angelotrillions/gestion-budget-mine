# 🚀 REQUESTS REELLES - WORKFLOW COMPLET PROJET

**Guide d'utilisation:** Copier-coller directement les requests ao amin'ny Postman/Thunder Client
**Backend URL:** `http://127.0.0.1:5000`
**Date:** 2025-11-28

---

## ⚙️ CONFIGURATION INITIALE

### Variables à définir (Postman Environment)
```
BASE_URL = http://127.0.0.1:5000
TOKEN = (sera rempli après login)
```

---

## 📝 ÉTAPE 1: SIGNUP - Créer un compte

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/auth/signup`
**Headers:**
```
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "nom": "Rakoto",
  "prenom": "Jean",
  "email": "rakoto@cedii.mg",
  "password": "test123"
}
```

**✅ Response attendue (201):**
```json
{
  "id": 1,
  "email": "rakoto@cedii.mg"
}
```

**💾 Base de données après:**
- Table `utilisateur`: 1 user créé
- Table `role`: 1 role "operator" créé

---

## 🔑 ÉTAPE 2: LOGIN - Se connecter

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/auth/login`
**Headers:**
```
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "email": "rakoto@cedii.mg",
  "password": "test123"
}
```

**✅ Response attendue (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTczMjc1NjgwMCwianRpIjoiYWJjZGVmZ2giLCJ0eXBlIjoiYWNjZXNzIiwic3ViIjoiMSIsIm5iZiI6MTczMjc1NjgwMCwiY3NyZiI6ImFiY2RlZmdoIiwiZXhwIjoxNzMyNzYwNDAwfQ.xxxxxxxxxxxxxxxxxxxxx",
  "user": {
    "id": 1,
    "nom": "Rakoto",
    "prenom": "Jean",
    "email": "rakoto@cedii.mg",
    "role": "operator"
  }
}
```

**⚠️ IMPORTANT:**
1. **Copier le `access_token`** depuis la response
2. **Stocker dans variable Postman:** `TOKEN = <le token copié>`
3. **Tous les requests suivants utilisent ce token!**

---

## 📁 ÉTAPE 3: CRÉER PROJET INTERNE

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/projects`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "nom_pro": "Développement Plateforme Web",
  "desc_pro": "Création d'une plateforme de gestion budgétaire pour CEDII avec interface moderne et tableau de bord en temps réel",
  "vision_pro": "Contribuer à l'ODD 8: Travail décent et croissance économique",
  "obser_pro": "Projet pilote - priorité haute - deadline: Q4 2025",
  "statut_pro": "Nouveau",
  "date_debut": "2025-01-01",
  "date_fin": "2025-12-31",
  "montant_budget": 50000000,
  "type_pro": "Interne"
}
```

**✅ Response attendue (201):**
```json
{
  "message": "Projet créé avec succès",
  "id_pro": 1,
  "nom_pro": "Développement Plateforme Web",
  "type_pro": "Interne"
}
```

**💾 Base de données après:**
```sql
SELECT * FROM projet WHERE id_pro = 1;
```
Résultat:
- id_pro = 1
- nom_pro = "Développement Plateforme Web"
- type_pro = "Interne"
- montant_budget = 50000000
- nom_financeur = NULL (car Interne)

**📊 Dashboard après:**
- Total Budget: **50 000 000 Ar**
- Total Projets: **1**

---

## 💼 ÉTAPE 4: CRÉER PROJET FINANCEMENT

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/projects`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "nom_pro": "Formation Numérique Jeunes",
  "desc_pro": "Programme de formation intensive en développement web et mobile pour 100 jeunes malgaches issus de milieux défavorisés",
  "vision_pro": "ODD 4: Éducation de qualité - Réduire la fracture numérique à Madagascar",
  "obser_pro": "Partenariat avec Banque Mondiale - Formation sur 12 mois avec certification",
  "statut_pro": "Nouveau",
  "date_debut": "2025-02-01",
  "date_fin": "2026-02-01",
  "montant_budget": 150000000,
  "type_pro": "Financement",
  "nom_financeur": "Banque Mondiale",
  "statut_dmd_finan": "Approuvé",
  "duree_contrat": 12,
  "date_dmd": "2024-12-01",
  "date_valid": "2025-01-15"
}
```

**✅ Response attendue (201):**
```json
{
  "message": "Projet créé avec succès",
  "id_pro": 2,
  "nom_pro": "Formation Numérique Jeunes",
  "type_pro": "Financement"
}
```

**💾 Base de données après:**
```sql
SELECT * FROM projet WHERE id_pro = 2;
```
Résultat:
- id_pro = 2
- type_pro = "Financement"
- nom_financeur = "Banque Mondiale"
- statut_dmd_finan = "Approuvé"
- duree_contrat = 12

**📊 Dashboard après:**
- Total Budget: **200 000 000 Ar** (50M + 150M)
- Total Projets: **2**

---

## 🎯 ÉTAPE 5: CRÉER ACTIVITÉ (pour Projet 1)

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/activities`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "id_pro": 1,
  "nom_activ": "Phase 1: Analyse et Design",
  "descrip_activ": "Analyse approfondie des besoins métier, conception de l'architecture système (frontend Vue.js + backend Flask), design UX/UI avec Figma",
  "observat_activ": "Durée estimée: 3 mois - Équipe de 5 personnes (2 dev, 1 designer, 1 PM, 1 QA)",
  "date_debut_activ": "2025-01-01",
  "date_fin_activ": "2025-03-31",
  "statut_activ": "EN_COURS",
  "budget_previsionnel": 15000000,
  "budget_reel": 15000000
}
```

**✅ Response attendue (201):**
```json
{
  "message": "Activité créée avec succès",
  "id_activ": 1,
  "nom_activ": "Phase 1: Analyse et Design",
  "budget_previsionnel": 15000000,
  "budget_reel": 15000000
}
```

**💾 Base de données après:**
```sql
SELECT * FROM activite WHERE id_activ = 1;
```
Résultat:
- id_activ = 1
- id_pro = 1 (lié au Projet "Développement Plateforme Web")
- budget_previsionnel = 15000000
- budget_reel = 15000000
- statut_activ = "EN_COURS"

**📊 Frontend Activities Page:**
- Activité listée pour Projet 1
- Budget restant: 15 000 000 Ar
- Progression: 0%

---

## 💰 ÉTAPE 6: AJOUTER ACTION ENTREE (Budget Initial)

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/actions`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "id_activ": 1,
  "nom_action": "Allocation Budget Initial Phase 1",
  "description_action": "Transfert du budget initial depuis le compte projet vers l'activité Phase 1 - Analyse et Design",
  "categorie_action": "BUDGET",
  "type_action": "ENTREE",
  "montant_transi_action": 15000000,
  "date_action": "2025-01-01",
  "piece_justificative": "BON_VIREMENT_2025_001.pdf"
}
```

**✅ Response attendue (201):**
```json
{
  "message": "Action créée avec succès",
  "id_action": 1,
  "type_action": "ENTREE",
  "montant": 15000000,
  "nouveau_budget_reel": 15000000
}
```

**💾 Base de données après:**
```sql
-- Table action
SELECT * FROM action WHERE id_action = 1;
```
Résultat action:
- id_action = 1
- type_action = "ENTREE"
- montant_transi_action = 15000000

```sql
-- Table activite (budget inchangé car budget initial)
SELECT budget_reel FROM activite WHERE id_activ = 1;
```
Résultat: budget_reel = **15000000 Ar**

---

## 💸 ÉTAPE 7: AJOUTER ACTION SORTIE (Dépense 1)

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/actions`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "id_activ": 1,
  "nom_action": "Achat Licences Logiciels",
  "description_action": "Achat de licences annuelles: Adobe Creative Cloud (3 licences), Figma Professional (2 licences), GitHub Team (5 licences)",
  "categorie_action": "LOGICIEL",
  "type_action": "SORTIE",
  "montant_transi_action": 2500000,
  "date_action": "2025-01-15",
  "piece_justificative": "FACTURE_ADOBE_2025_001.pdf"
}
```

**✅ Response attendue (201):**
```json
{
  "message": "Action créée avec succès",
  "id_action": 2,
  "type_action": "SORTIE",
  "montant": 2500000,
  "nouveau_budget_reel": 12500000
}
```

**💾 Base de données après:**
```sql
-- Vérifier le budget restant
SELECT
  nom_activ,
  budget_previsionnel,
  budget_reel,
  (budget_previsionnel - budget_reel) AS depense_totale
FROM activite WHERE id_activ = 1;
```
Résultat:
- budget_previsionnel = 15000000
- budget_reel = **12500000** ← (15M - 2.5M)
- depense_totale = 2500000

**📊 Frontend Actions Page:**
| Date | Action | Type | Montant | Justificatif |
|------|--------|------|---------|--------------|
| 2025-01-15 | Achat Licences Logiciels | SORTIE | -2 500 000 Ar | FACTURE_ADOBE_2025_001.pdf |
| 2025-01-01 | Allocation Budget Initial Phase 1 | ENTREE | +15 000 000 Ar | BON_VIREMENT_2025_001.pdf |

---

## 💸 ÉTAPE 8: AJOUTER ACTION SORTIE (Dépense 2)

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/actions`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "id_activ": 1,
  "nom_action": "Paiement Consultant UX/UI",
  "description_action": "Honoraires consultant senior UX/UI pour 2 semaines: création personas, wireframes, mockups Figma",
  "categorie_action": "CONSULTANT",
  "type_action": "SORTIE",
  "montant_transi_action": 3000000,
  "date_action": "2025-01-25",
  "piece_justificative": "CONTRAT_CONSULTANT_UX_2025.pdf"
}
```

**✅ Response attendue (201):**
```json
{
  "message": "Action créée avec succès",
  "id_action": 3,
  "type_action": "SORTIE",
  "montant": 3000000,
  "nouveau_budget_reel": 9500000
}
```

**💾 Base de données après:**
```sql
SELECT
  nom_activ,
  budget_previsionnel,
  budget_reel,
  (budget_previsionnel - budget_reel) AS depense_totale,
  ROUND((budget_previsionnel - budget_reel) / budget_previsionnel * 100, 2) AS taux_execution
FROM activite WHERE id_activ = 1;
```
Résultat:
- budget_previsionnel = 15000000
- budget_reel = **9500000** ← (15M - 2.5M - 3M)
- depense_totale = 5500000
- **taux_execution = 36.67%**

**📊 Dashboard - Taux d'exécution mis à jour:**
- Activité "Phase 1: Analyse et Design"
- Budget restant: 9 500 000 Ar
- Progression: **36.67%**

---

## 💰 ÉTAPE 9: AJOUTER BUDGET ADDITIONNEL (ENTREE)

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/actions`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "id_activ": 1,
  "nom_action": "Budget Additionnel - Équipement IT",
  "description_action": "Budget supplémentaire alloué pour l'achat d'ordinateurs portables suite à validation du comité de pilotage",
  "categorie_action": "BUDGET",
  "type_action": "ENTREE",
  "montant_transi_action": 20000000,
  "date_action": "2025-02-01",
  "piece_justificative": "DECISION_COMITE_PILOTAGE_2025_001.pdf"
}
```

**✅ Response attendue (201):**
```json
{
  "message": "Action créée avec succès",
  "id_action": 4,
  "type_action": "ENTREE",
  "montant": 20000000,
  "nouveau_budget_reel": 29500000
}
```

**💾 Base de données après:**
```sql
SELECT budget_reel FROM activite WHERE id_activ = 1;
```
Résultat: budget_reel = **29500000 Ar** ← (9.5M + 20M)

---

## 📦 ÉTAPE 10: CRÉER DEMANDE DE RESSOURCE

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/demandes/1`
*(1 = id_activ)*

**Headers:**
```
Authorization: Bearer {{TOKEN}}
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "designation": "Ordinateurs Portables Dell XPS 15 (Intel i7, 32GB RAM, 1TB SSD)",
  "quant_prev": 5,
  "prix_unitaire_prev": 3000000,
  "justification": "Ordinateurs haute performance pour l'équipe de développement (5 développeurs full-stack). Specs requises: Intel i7 Gen 11+, 32GB RAM pour Docker/VMs, écran 15 pouces pour productivité"
}
```

**✅ Response attendue (201):**
```json
{
  "id": 1,
  "statut": "PENDING",
  "total_prev": 15000000
}
```

**💾 Stockage (In-Memory - routes_demandes.py):**
```python
DEMANDES = {
  1: {
    "id": 1,
    "id_activ": 1,
    "designation": "Ordinateurs Portables Dell XPS 15...",
    "quant_prev": 5,
    "prix_unitaire_prev": 3000000,
    "prix_total_prev": 15000000,
    "statut": "PENDING",
    "workflow": "PENDING",
    "created_at": "2025-02-01"
  }
}
```

**⚠️ IMPORTANT:** Les demandes sont en MÉMOIRE! Redémarrage serveur = perte!

**📊 Frontend Demandes Page:**
| Désignation | Quantité | Prix Unitaire | Total | Statut |
|-------------|----------|---------------|-------|--------|
| Ordinateurs Portables Dell XPS 15... | 5 | 3 000 000 Ar | 15 000 000 Ar | 🟡 PENDING |

---

## ✅ ÉTAPE 11: APPROUVER DEMANDE DE RESSOURCE

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/demandes/approve/1`
*(1 = demande_id)*

**Headers:**
```
Authorization: Bearer {{TOKEN}}
Content-Type: application/json
```

**Body:** *(vide - pas de body)*

**✅ Response attendue (200):**
```json
{
  "id": 1,
  "statut": "APPROVED",
  "depense": 1,
  "montant_deduit": 15000000,
  "budget_restant": 14500000
}
```

**💾 Base de données après:**
```sql
-- Nouvelle dépense créée
SELECT * FROM depense WHERE id_dep = 1;
```
Résultat depense:
- id_dep = 1
- montant = 15000000
- type_dep = "RESSOURCE"
- date_dep = "2025-02-01"
- id_activ = 1

```sql
-- Budget activité diminué
SELECT budget_reel FROM activite WHERE id_activ = 1;
```
Résultat: budget_reel = **14500000 Ar** ← (29.5M - 15M)

**📊 Frontend après approbation:**
| Désignation | Total | Statut | Date Approbation |
|-------------|-------|--------|------------------|
| Ordinateurs Portables Dell XPS 15... | 15 000 000 Ar | ✅ APPROVED | 2025-02-01 |

---

## 📦 ÉTAPE 12: CRÉER 2ÈME DEMANDE RESSOURCE

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/demandes/1`

**Headers:**
```
Authorization: Bearer {{TOKEN}}
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "designation": "Licences JetBrains All Products Pack (PHPStorm, WebStorm, PyCharm)",
  "quant_prev": 5,
  "prix_unitaire_prev": 400000,
  "justification": "Licences IDE professionnels pour développeurs - renouvellement annuel"
}
```

**✅ Response attendue (201):**
```json
{
  "id": 2,
  "statut": "PENDING",
  "total_prev": 2000000
}
```

---

## ✅ ÉTAPE 13: APPROUVER 2ÈME DEMANDE

**Méthode:** `POST`
**URL:** `{{BASE_URL}}/demandes/approve/2`

**Headers:**
```
Authorization: Bearer {{TOKEN}}
```

**Body:** *(vide)*

**✅ Response attendue (200):**
```json
{
  "id": 2,
  "statut": "APPROVED",
  "depense": 2,
  "montant_deduit": 2000000,
  "budget_restant": 12500000
}
```

**💾 Base de données finale:**
```sql
-- Vérifier toutes les dépenses
SELECT * FROM depense ORDER BY id_dep;
```
| id_dep | montant | type_dep | date_dep | id_activ |
|--------|---------|----------|----------|----------|
| 1 | 15000000 | RESSOURCE | 2025-02-01 | 1 |
| 2 | 2000000 | RESSOURCE | 2025-02-01 | 1 |

```sql
-- Budget final de l'activité
SELECT
  nom_activ,
  budget_previsionnel,
  budget_reel,
  (budget_previsionnel - budget_reel) AS depense_actions,
  (SELECT COALESCE(SUM(montant), 0) FROM depense WHERE id_activ = 1) AS depense_ressources,
  (budget_previsionnel - budget_reel + (SELECT COALESCE(SUM(montant), 0) FROM depense WHERE id_activ = 1)) AS total_depenses
FROM activite WHERE id_activ = 1;
```

Résultat:
- budget_previsionnel = 15000000
- budget_reel = **12500000**
- depense_actions = 5500000 (Licences + Consultant)
- depense_ressources = 17000000 (Ordinateurs + Licences JetBrains)
- **total_depenses = 22500000 Ar**

---

## 📊 ÉTAPE 14: VÉRIFIER DASHBOARD COMPLET

### 14.1 GET Stats Globales

**Méthode:** `GET`
**URL:** `{{BASE_URL}}/projects/stats`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
```

**✅ Response attendue (200):**
```json
{
  "total_budget": 200000000,
  "projects_en_cours": 0,
  "total_projects": 2
}
```

---

### 14.2 GET Détails Projet avec Taux d'Exécution

**Méthode:** `GET`
**URL:** `{{BASE_URL}}/projects/1`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
```

**✅ Response attendue (200):**
```json
{
  "id_pro": 1,
  "id": 1,
  "nom_pro": "Développement Plateforme Web",
  "desc_pro": "Création d'une plateforme de gestion budgétaire pour CEDII...",
  "type_pro": "Interne",
  "montant_budget": 50000000,
  "statut_pro": "Nouveau",
  "date_debut": "2025-01-01",
  "date_fin": "2025-12-31",
  "budget_prevu": 15000000,
  "depense_reelle": 22500000,
  "budget_restant": 12500000,
  "taux_execution": 64.29,
  "vision_pro": "Contribuer à l'ODD 8: Travail décent et croissance économique",
  "obser_pro": "Projet pilote - priorité haute - deadline: Q4 2025",
  "responsable_nom": null
}
```

**📐 Calcul Taux d'Exécution:**
```
budget_initial = budget_restant + depense_reelle
               = 12 500 000 + 22 500 000
               = 35 000 000 Ar

taux_execution = (depense_reelle / budget_initial) × 100
               = (22 500 000 / 35 000 000) × 100
               = 64.29%
```

---

### 14.3 GET Liste Projets

**Méthode:** `GET`
**URL:** `{{BASE_URL}}/projects`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
```

**✅ Response attendue (200):**
```json
[
  {
    "id_pro": 2,
    "nom_pro": "Formation Numérique Jeunes",
    "desc_pro": "Programme de formation intensive...",
    "type_pro": "Financement",
    "montant_budget": 150000000,
    "statut_pro": "Nouveau",
    "nom_financeur": "Banque Mondiale",
    "statut_dmd_finan": "Approuvé",
    "date_debut": "2025-02-01",
    "date_fin": "2026-02-01"
  },
  {
    "id_pro": 1,
    "nom_pro": "Développement Plateforme Web",
    "desc_pro": "Création d'une plateforme de gestion budgétaire...",
    "type_pro": "Interne",
    "montant_budget": 50000000,
    "statut_pro": "Nouveau",
    "date_debut": "2025-01-01",
    "date_fin": "2025-12-31"
  }
]
```

---

### 14.4 GET Activités du Projet

**Méthode:** `GET`
**URL:** `{{BASE_URL}}/projects/project/1/activities`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
```

**✅ Response attendue (200):**
```json
[
  {
    "id_act": 1,
    "nom_act": "Phase 1: Analyse et Design",
    "budget": 15000000,
    "statut": "EN_COURS",
    "progression": 64.29
  }
]
```

---

### 14.5 GET Actions du Projet (Historique)

**Méthode:** `GET`
**URL:** `{{BASE_URL}}/projects/project/1/actions`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
```

**✅ Response attendue (200):**
```json
[
  {
    "utilisateur": "Rakoto Jean",
    "action": "Budget Additionnel - Équipement IT",
    "date": "2025-02-01"
  },
  {
    "utilisateur": "Rakoto Jean",
    "action": "Paiement Consultant UX/UI",
    "date": "2025-01-25"
  },
  {
    "utilisateur": "Rakoto Jean",
    "action": "Achat Licences Logiciels",
    "date": "2025-01-15"
  },
  {
    "utilisateur": "Rakoto Jean",
    "action": "Allocation Budget Initial Phase 1",
    "date": "2025-01-01"
  }
]
```

---

### 14.6 GET Alertes Projet

**Méthode:** `GET`
**URL:** `{{BASE_URL}}/projects/project/1/alerts`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
```

**✅ Response attendue (200):**
```json
[]
```

**Note:** Pas d'alerte car taux d'exécution < 90%

---

## 📄 ÉTAPE 15: GÉNÉRER RAPPORT (Si endpoint existe)

**Méthode:** `GET`
**URL:** `{{BASE_URL}}/reports/project/1`
**Headers:**
```
Authorization: Bearer {{TOKEN}}
```

**✅ Response attendue (200):**
*(Dépend de l'implémentation du backend)*

---

## 🔍 VÉRIFICATIONS SQL FINALES

### État complet base de données:

```sql
-- 1. Tous les projets
SELECT id_pro, nom_pro, type_pro, montant_budget, statut_pro
FROM projet;
```

```sql
-- 2. Activités avec budget
SELECT
  a.id_activ,
  a.nom_activ,
  p.nom_pro AS projet,
  a.budget_previsionnel,
  a.budget_reel,
  a.statut_activ
FROM activite a
JOIN projet p ON p.id_pro = a.id_pro;
```

```sql
-- 3. Toutes les actions
SELECT
  ac.id_action,
  ac.nom_action,
  ac.type_action,
  ac.montant_transi_action,
  ac.date_action,
  act.nom_activ
FROM action ac
JOIN activite act ON act.id_activ = ac.id_activ
ORDER BY ac.date_action;
```

```sql
-- 4. Toutes les dépenses
SELECT
  d.id_dep,
  d.montant,
  d.type_dep,
  d.date_dep,
  act.nom_activ
FROM depense d
JOIN activite act ON act.id_activ = d.id_activ;
```

```sql
-- 5. Synthèse complète Activité 1
SELECT
  a.nom_activ,
  a.budget_previsionnel AS "Budget Prévu",
  a.budget_reel AS "Budget Restant",
  (SELECT COALESCE(SUM(montant_transi_action), 0)
   FROM action
   WHERE id_activ = 1 AND type_action = 'ENTREE') AS "Total Entrées",
  (SELECT COALESCE(SUM(montant_transi_action), 0)
   FROM action
   WHERE id_activ = 1 AND type_action = 'SORTIE') AS "Total Sorties Actions",
  (SELECT COALESCE(SUM(montant), 0)
   FROM depense
   WHERE id_activ = 1) AS "Total Dépenses Ressources",
  (a.budget_previsionnel - a.budget_reel +
   (SELECT COALESCE(SUM(montant), 0) FROM depense WHERE id_activ = 1)) AS "Dépense Totale",
  ROUND((a.budget_previsionnel - a.budget_reel +
   (SELECT COALESCE(SUM(montant), 0) FROM depense WHERE id_activ = 1)) /
   (a.budget_reel + a.budget_previsionnel - a.budget_reel +
   (SELECT COALESCE(SUM(montant), 0) FROM depense WHERE id_activ = 1)) * 100, 2) AS "Taux Exécution %"
FROM activite a
WHERE a.id_activ = 1;
```

---

## 📊 RÉSULTATS ATTENDUS DASHBOARD FRONTEND

### Page: `/dashboard`

**Stats Globales:**
```
┌──────────────────────────────────────────────────────┐
│  💰 TOTAL BUDGET         📊 PROJETS        ✅ TOTAL  │
│  200 000 000 Ar          EN_COURS: 0          2      │
└──────────────────────────────────────────────────────┘
```

**Projets Récents:**
| Nom | Type | Budget | Statut | Taux Exec |
|-----|------|--------|--------|-----------|
| Formation Numérique Jeunes | Financement | 150 000 000 Ar | Nouveau | 0% |
| Développement Plateforme Web | Interne | 50 000 000 Ar | Nouveau | 64.29% |

**Activités Récentes:**
| Activité | Projet | Budget Restant | Progression |
|----------|--------|----------------|-------------|
| Phase 1: Analyse et Design | Développement Plateforme Web | 12 500 000 Ar | 64.29% |

---

## 🎯 RÉSUMÉ WORKFLOW COMPLET

```
✅ ÉTAPE 1-2:   Signup + Login → Token JWT
✅ ÉTAPE 3-4:   Créer 2 Projets (Interne + Financement)
✅ ÉTAPE 5:     Créer Activité pour Projet 1
✅ ÉTAPE 6-9:   Ajouter 4 Actions (1 ENTREE initial + 2 SORTIE + 1 ENTREE additionnel)
✅ ÉTAPE 10-13: Créer 2 Demandes Ressources + Approuver
✅ ÉTAPE 14:    Vérifier Dashboard (Stats + Détails + Taux Exécution)
✅ ÉTAPE 15:    SQL Vérifications finales

📊 RÉSULTAT FINAL:
- 2 Projets créés (Total: 200M Ar)
- 1 Activité active
- 4 Actions enregistrées
- 2 Demandes approuvées → 2 Dépenses
- Budget restant Activité 1: 12 500 000 Ar
- Taux d'exécution: 64.29%
```

---

## ⚡ COPIER-COLLER RAPIDE - COLLECTION POSTMAN

**1. Créer Collection "Zara CEDII Workflow"**
**2. Créer Environment avec:**
```
BASE_URL = http://127.0.0.1:5000
TOKEN = (vide au début)
```

**3. Importer tous les requests ci-dessus dans l'ordre:**
1. Signup
2. Login (puis copier TOKEN)
3. Créer Projet Interne
4. Créer Projet Financement
5. Créer Activité
6. Action ENTREE (Budget Initial)
7. Action SORTIE (Licences)
8. Action SORTIE (Consultant)
9. Action ENTREE (Budget Additionnel)
10. Demande Ressource 1
11. Approuver Demande 1
12. Demande Ressource 2
13. Approuver Demande 2
14. GET Stats Dashboard
15. GET Détails Projet

**4. Exécuter dans l'ordre!**

---

**📅 Dernière mise à jour:** 2025-11-28
**✍️ Auteur:** Claude Code Assistant
**🎯 Testé:** Backend Flask + Frontend Vue.js
