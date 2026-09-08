#!/bin/bash
# =============================================================================
# TEST WORKFLOW DEMANDES (P1) - Complet & Rigoureux
# =============================================================================
# Tests:
# 1. Lojika REJECT Demande (POST /demandes_db/reject/<id>)
# 2. CRUD Ressource (POST/GET/PUT/DELETE /ressources)
# 3. Lojika APPROVE Demande avec Transaction (POST /demandes_db/approve/<id>)
# =============================================================================

BASE_URL="http://localhost:5000"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Variables globales
ADMIN_TOKEN=""
IT_MANAGER_TOKEN=""
USER_TOKEN=""
PROJECT_ID=""
ACTIVITY_ID=""
RESSOURCE_ID=""
DEMANDE_ID=""

echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  TEST WORKFLOW DEMANDES (P1) - Version Complète      ║${NC}"
echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
echo ""

# =============================================================================
# FONCTION: Login
# =============================================================================
login_user() {
    local email=$1
    local password=$2
    local role_name=$3

    echo -e "${YELLOW}→ Login: $email ($role_name)${NC}" >&2

    response=$(curl -s -X POST "$BASE_URL/auth/login" \
        -H "Content-Type: application/json" \
        -d "{\"email\":\"$email\", \"password\":\"$password\"}")

    token=$(echo "$response" | grep -o '"access_token": "[^"]*"' | cut -d'"' -f4)

    if [ -z "$token" ]; then
        echo -e "${RED}✗ Échec login $role_name${NC}" >&2
        echo "Response: $response" >&2
        exit 1
    fi

    echo -e "${GREEN}✓ Login réussi: $role_name${NC}" >&2
    echo "$token"
}

# =============================================================================
# ÉTAPE 1: Login des utilisateurs
# =============================================================================
echo -e "\n${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 1: Login des utilisateurs${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

ADMIN_TOKEN=$(login_user "admin@test.com" "admin123" "Admin")
IT_MANAGER_TOKEN=$(login_user "manager@test.com" "manager123" "IT Manager")
USER_TOKEN=$(login_user "user@test.com" "user123" "User")

echo ""

# =============================================================================
# ÉTAPE 2: Créer un Projet et une Activité
# =============================================================================
echo -e "\n${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 2: Création Projet & Activité${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

echo -e "${YELLOW}→ Création d'un projet...${NC}"
response=$(curl -s -X POST "$BASE_URL/projects/" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "nom_pro":"Projet Test Workflow P1",
        "desc_pro":"Test du workflow demandes ressources",
        "date_debut":"2025-01-01",
        "date_fin":"2025-12-31",
        "montant_budget":50000000,
        "type_pro":"Interne"
    }')

PROJECT_ID=$(echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('id_pro',''))")
if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}✗ Échec création projet${NC}"
    echo "Response: $response"
    exit 1
fi
echo -e "${GREEN}✓ Projet créé: ID=$PROJECT_ID${NC}"

echo -e "${YELLOW}→ Création d'une activité...${NC}"
response=$(curl -s -X POST "$BASE_URL/activities/$PROJECT_ID" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "nom_activ":"Activité Test",
        "desc_activ":"Activité pour tester workflow",
        "budget_previsionnel":10000000
    }')

ACTIVITY_ID=$(echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('id',d.get('id_activ','')))")
if [ -z "$ACTIVITY_ID" ]; then
    echo -e "${RED}✗ Échec création activité${NC}"
    echo "Response: $response"
    exit 1
fi
echo -e "${GREEN}✓ Activité créée: ID=$ACTIVITY_ID${NC}"

echo ""

# =============================================================================
# ÉTAPE 3: TEST CRUD RESSOURCE (Admin Only)
# =============================================================================
echo -e "\n${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 3: TEST CRUD RESSOURCE${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

# Test 3.1: POST /ressources (Admin)
echo -e "${YELLOW}→ Test 3.1: Création Ressource (Admin)${NC}"
response=$(curl -s -X POST "$BASE_URL/ressources/" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "designation":"Ordinateur Portable HP",
        "description":"PC portable pour développement",
        "catalogue":"MATERIELLE",
        "unite":"pièce",
        "duree_vie_estim":36
    }')

RESSOURCE_ID=$(echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('id',''))")
if [ -z "$RESSOURCE_ID" ]; then
    echo -e "${RED}✗ Échec création ressource${NC}"
    echo "Response: $response"
    exit 1
fi
echo -e "${GREEN}✓ Ressource créée: ID=$RESSOURCE_ID${NC}"

# Test 3.2: POST /ressources (User - devrait échouer)
echo -e "${YELLOW}→ Test 3.2: Création Ressource (User - doit échouer)${NC}"
response=$(curl -s -X POST "$BASE_URL/ressources/" \
    -H "Authorization: Bearer $USER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "designation":"Test Unauthorized",
        "catalogue":"MATERIELLE"
    }')

if echo "$response" | grep -q "INSUFFICIENT_PERMISSIONS"; then
    echo -e "${GREEN}✓ RBAC fonctionne: User ne peut pas créer de ressource${NC}"
else
    echo -e "${RED}✗ RBAC ne fonctionne pas: User a pu créer une ressource!${NC}"
    echo "Response: $response"
    exit 1
fi

# Test 3.3: GET /ressources (accessible à tous)
echo -e "${YELLOW}→ Test 3.3: Liste Ressources (User)${NC}"
response=$(curl -s -X GET "$BASE_URL/ressources/" \
    -H "Authorization: Bearer $USER_TOKEN")

if echo "$response" | grep -q "Ordinateur Portable HP"; then
    echo -e "${GREEN}✓ Liste ressources accessible${NC}"
else
    echo -e "${RED}✗ Impossible de lister les ressources${NC}"
    echo "Response: $response"
    exit 1
fi

# Test 3.4: PUT /ressources (Admin)
echo -e "${YELLOW}→ Test 3.4: Modification Ressource (Admin)${NC}"
response=$(curl -s -X PUT "$BASE_URL/ressources/$RESSOURCE_ID" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "designation":"Ordinateur Portable HP ProBook",
        "description":"PC portable pour développement (mis à jour)"
    }')

if echo "$response" | grep -q "Resource updated successfully"; then
    echo -e "${GREEN}✓ Ressource modifiée${NC}"
else
    echo -e "${RED}✗ Échec modification ressource${NC}"
    echo "Response: $response"
    exit 1
fi

echo ""

# =============================================================================
# ÉTAPE 4: Créer une Demande Ressource
# =============================================================================
echo -e "\n${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 4: Création Demande Ressource${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

echo -e "${YELLOW}→ Création d'une demande ressource...${NC}"
response=$(curl -s -X POST "$BASE_URL/demandes_db/$ACTIVITY_ID" \
    -H "Authorization: Bearer $USER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "designation":"Ordinateur pour développeur",
        "type_ressource":"MATERIELLE",
        "quant_prev":2,
        "prix_unitaire_prev":3000000,
        "justification":"Besoin urgent pour nouveaux développeurs",
        "id_ress":'$RESSOURCE_ID'
    }')

DEMANDE_ID=$(echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('id',''))")
if [ -z "$DEMANDE_ID" ]; then
    echo -e "${RED}✗ Échec création demande${NC}"
    echo "Response: $response"
    exit 1
fi
echo -e "${GREEN}✓ Demande créée: ID=$DEMANDE_ID (Montant: 6,000,000)${NC}"

echo ""

# =============================================================================
# ÉTAPE 5: TEST LOJIKA REJECT (avec RBAC)
# =============================================================================
echo -e "\n${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 5: TEST LOJIKA REJECT${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

# Test 5.1: Reject par User (doit échouer)
echo -e "${YELLOW}→ Test 5.1: Reject par User (doit échouer)${NC}"
response=$(curl -s -X POST "$BASE_URL/demandes_db/reject/$DEMANDE_ID" \
    -H "Authorization: Bearer $USER_TOKEN")

if echo "$response" | grep -q "INSUFFICIENT_PERMISSIONS"; then
    echo -e "${GREEN}✓ RBAC fonctionne: User ne peut pas rejeter${NC}"
else
    echo -e "${RED}✗ RBAC ne fonctionne pas: User a pu rejeter!${NC}"
    echo "Response: $response"
    exit 1
fi

# Test 5.2: Reject par IT Manager (doit réussir)
echo -e "${YELLOW}→ Test 5.2: Reject par IT Manager (doit réussir)${NC}"
response=$(curl -s -X POST "$BASE_URL/demandes_db/reject/$DEMANDE_ID" \
    -H "Authorization: Bearer $IT_MANAGER_TOKEN")

if echo "$response" | grep -q "REJECTED"; then
    echo -e "${GREEN}✓ Demande rejetée avec succès par IT Manager${NC}"
else
    echo -e "${RED}✗ Échec rejet demande${NC}"
    echo "Response: $response"
    exit 1
fi

# Test 5.3: Tentative de re-reject (doit échouer)
echo -e "${YELLOW}→ Test 5.3: Tentative de re-reject (doit échouer)${NC}"
response=$(curl -s -X POST "$BASE_URL/demandes_db/reject/$DEMANDE_ID" \
    -H "Authorization: Bearer $ADMIN_TOKEN")

if echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); exit(0 if 'déjà été traitée' in d.get('msg','') else 1)"; then
    echo -e "${GREEN}✓ Protection contre double rejet fonctionne${NC}"
else
    echo -e "${RED}✗ Protection double rejet ne fonctionne pas${NC}"
    echo "Response: $response"
    exit 1
fi

echo ""

# =============================================================================
# ÉTAPE 6: TEST LOJIKA APPROVE avec Transaction
# =============================================================================
echo -e "\n${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 6: TEST LOJIKA APPROVE (Transaction Atomique)${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

# Créer une nouvelle demande pour test approve
echo -e "${YELLOW}→ Création nouvelle demande pour test approve...${NC}"
response=$(curl -s -X POST "$BASE_URL/demandes_db/$ACTIVITY_ID" \
    -H "Authorization: Bearer $USER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "designation":"Serveur de développement",
        "type_ressource":"MATERIELLE",
        "quant_prev":1,
        "prix_unitaire_prev":5000000,
        "justification":"Serveur pour tests"
    }')

DEMANDE_ID_2=$(echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('id',''))")
echo -e "${GREEN}✓ Nouvelle demande créée: ID=$DEMANDE_ID_2 (Montant: 5,000,000)${NC}"

# Test 6.1: Vérifier budget AVANT approbation
echo -e "${YELLOW}→ Test 6.1: Vérification budget activité...${NC}"
response=$(curl -s -X GET "$BASE_URL/activities/item/$ACTIVITY_ID" \
    -H "Authorization: Bearer $ADMIN_TOKEN")

budget_prev=$(echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('prev',0))")
budget_reel=$(echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('reel',0))")
budget_dispo=$((budget_prev - budget_reel))

echo -e "${GREEN}  Budget Prévisionnel: $budget_prev${NC}"
echo -e "${GREEN}  Budget Réel: $budget_reel${NC}"
echo -e "${GREEN}  Budget Disponible: $budget_dispo${NC}"

# Test 6.2: Approve par User (doit échouer - RBAC)
echo -e "${YELLOW}→ Test 6.2: Approve par User (doit échouer)${NC}"
response=$(curl -s -X POST "$BASE_URL/demandes_db/approve/$DEMANDE_ID_2" \
    -H "Authorization: Bearer $USER_TOKEN")

if echo "$response" | grep -q "INSUFFICIENT_PERMISSIONS"; then
    echo -e "${GREEN}✓ RBAC fonctionne: User ne peut pas approuver${NC}"
else
    echo -e "${RED}✗ RBAC ne fonctionne pas: User a pu approuver!${NC}"
    echo "Response: $response"
    exit 1
fi

# Test 6.3: Approve par Admin (doit réussir with Transaction)
echo -e "${YELLOW}→ Test 6.3: Approve par Admin (Transaction Atomique)${NC}"
response=$(curl -s -X POST "$BASE_URL/demandes_db/approve/$DEMANDE_ID_2" \
    -H "Authorization: Bearer $ADMIN_TOKEN")

if echo "$response" | grep -q "APPROVED"; then
    echo -e "${GREEN}✓ Demande approuvée avec succès${NC}"

    # Vérifier que ACTION a été créée
    action_id=$(echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('action_id',''))")
    depense_id=$(echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('depense_id',''))")

    if [ ! -z "$action_id" ] && [ ! -z "$depense_id" ]; then
        echo -e "${GREEN}  → ACTION créée: ID=$action_id${NC}"
        echo -e "${GREEN}  → DEPENSE créée: ID=$depense_id${NC}"
    else
        echo -e "${RED}✗ ACTION ou DEPENSE non créée!${NC}"
        echo "Response: $response"
        exit 1
    fi
else
    echo -e "${RED}✗ Échec approbation demande${NC}"
    echo "Response: $response"
    exit 1
fi

# Test 6.4: Vérifier budget APRÈS approbation
echo -e "${YELLOW}→ Test 6.4: Vérification budget après approbation...${NC}"
response=$(curl -s -X GET "$BASE_URL/activities/item/$ACTIVITY_ID" \
    -H "Authorization: Bearer $ADMIN_TOKEN")

new_budget_reel=$(echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('reel',0))")
expected_budget_reel=$((budget_reel - 5000000))

if [ "$new_budget_reel" -eq "$expected_budget_reel" ]; then
    echo -e "${GREEN}✓ Budget réel correctement mis à jour: $new_budget_reel${NC}"
else
    echo -e "${RED}✗ Budget réel incorrect!${NC}"
    echo -e "  Attendu: $expected_budget_reel, Reçu: $new_budget_reel"
    exit 1
fi

# Test 6.5: Test Guard Budget Insuffisant
echo -e "${YELLOW}→ Test 6.5: Test Guard Budget Insuffisant...${NC}"
response=$(curl -s -X POST "$BASE_URL/demandes_db/$ACTIVITY_ID" \
    -H "Authorization: Bearer $USER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "designation":"Demande excessive",
        "type_ressource":"MATERIELLE",
        "quant_prev":1,
        "prix_unitaire_prev":50000000,
        "justification":"Test budget insuffisant"
    }')

DEMANDE_ID_3=$(echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('id',''))")

response=$(curl -s -X POST "$BASE_URL/demandes_db/approve/$DEMANDE_ID_3" \
    -H "Authorization: Bearer $ADMIN_TOKEN")

if echo "$response" | python3 -c "import sys,json; d=json.load(sys.stdin); exit(0 if 'Budget insuffisant' in d.get('msg','') else 1)"; then
    echo -e "${GREEN}✓ Guard Budget fonctionne: approbation refusée${NC}"
else
    echo -e "${RED}✗ Guard Budget ne fonctionne pas!${NC}"
    echo "Response: $response"
    exit 1
fi

echo ""

# =============================================================================
# ÉTAPE 7: Vérifier ACTION et DEPENSE créées
# =============================================================================
echo -e "\n${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 7: Vérification ACTION & DEPENSE${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

echo -e "${YELLOW}→ Liste des actions de l'activité...${NC}"
response=$(curl -s -X GET "$BASE_URL/actions/$ACTIVITY_ID" \
    -H "Authorization: Bearer $ADMIN_TOKEN")

if echo $response | grep -q "Approbation Demande"; then
    echo -e "${GREEN}✓ ACTION trouvée dans la liste${NC}"
else
    echo -e "${RED}✗ ACTION non trouvée!${NC}"
    exit 1
fi

echo ""

# =============================================================================
# RÉSUMÉ FINAL
# =============================================================================
echo -e "\n${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║           RÉSUMÉ - TESTS WORKFLOW P1                  ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}✓ Étape 1: Login utilisateurs (Admin, IT Manager, User)${NC}"
echo -e "${GREEN}✓ Étape 2: Création Projet & Activité${NC}"
echo -e "${GREEN}✓ Étape 3: CRUD Ressource (RBAC Admin vérifié)${NC}"
echo -e "${GREEN}✓ Étape 4: Création Demande Ressource${NC}"
echo -e "${GREEN}✓ Étape 5: Lojika REJECT (RBAC vérifié)${NC}"
echo -e "${GREEN}✓ Étape 6: Lojika APPROVE (Transaction Atomique + Guards)${NC}"
echo -e "${GREEN}✓ Étape 7: Vérification ACTION & DEPENSE${NC}"
echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}   TOUS LES TESTS SONT PASSÉS AVEC SUCCÈS! ✓✓✓${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo ""
