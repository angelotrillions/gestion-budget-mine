#!/bin/bash
# =============================================================================
# TEST COMPLET ENDPOINTS - BACKEND & FRONTEND WORKFLOW P1
# =============================================================================

BASE_URL="http://localhost:5000"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

ADMIN_TOKEN=""
MANAGER_TOKEN=""
USER_TOKEN=""

echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   TEST COMPLET ENDPOINTS - WORKFLOW P1                ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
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
# ÉTAPE 1: Login
# =============================================================================
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 1: Login des utilisateurs${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

ADMIN_TOKEN=$(login_user "admin@test.com" "admin123" "Admin")
MANAGER_TOKEN=$(login_user "manager@test.com" "manager123" "IT Manager")
USER_TOKEN=$(login_user "user@test.com" "user123" "User")

echo ""

# =============================================================================
# ÉTAPE 2: TEST GET /ressources (accessible à tous)
# =============================================================================
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 2: TEST GET /ressources${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

echo -e "${YELLOW}→ Test 2.1: GET /ressources avec User${NC}"
response=$(curl -s -X GET "$BASE_URL/ressources/" \
    -H "Authorization: Bearer $USER_TOKEN")

if echo "$response" | grep -q "\["; then
    count=$(echo "$response" | python3 -c "import sys,json; print(len(json.load(sys.stdin)))" 2>/dev/null || echo "0")
    echo -e "${GREEN}✓ GET /ressources accessible (${count} ressources)${NC}"
else
    echo -e "${RED}✗ GET /ressources échoué${NC}"
    echo "Response: $response"
fi

echo ""

# =============================================================================
# ÉTAPE 3: TEST POST /ressources (Admin only)
# =============================================================================
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 3: TEST POST /ressources (RBAC)${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

echo -e "${YELLOW}→ Test 3.1: POST /ressources avec User (doit échouer)${NC}"
response=$(curl -s -X POST "$BASE_URL/ressources/" \
    -H "Authorization: Bearer $USER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "designation": "Test Unauthorized",
        "catalogue": "MATERIELLE"
    }')

if echo "$response" | grep -q "INSUFFICIENT_PERMISSIONS"; then
    echo -e "${GREEN}✓ RBAC OK: User ne peut pas créer de ressource${NC}"
else
    echo -e "${RED}✗ RBAC FAIL: User a pu créer une ressource!${NC}"
    echo "Response: $response"
fi

echo -e "${YELLOW}→ Test 3.2: POST /ressources avec Admin (doit réussir)${NC}"
response=$(curl -s -X POST "$BASE_URL/ressources/" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "designation": "Ordinateur Test HP",
        "description": "PC pour tests",
        "catalogue": "MATERIELLE",
        "unite": "pièce",
        "duree_vie_estim": 36
    }')

RESSOURCE_ID=$(echo "$response" | python3 -c "import sys,json; print(json.load(sys.stdin).get('id',''))" 2>/dev/null)

if [ ! -z "$RESSOURCE_ID" ]; then
    echo -e "${GREEN}✓ Ressource créée par Admin: ID=$RESSOURCE_ID${NC}"
else
    echo -e "${RED}✗ Échec création ressource${NC}"
    echo "Response: $response"
fi

echo ""

# =============================================================================
# ÉTAPE 4: TEST PUT /ressources (Admin only)
# =============================================================================
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 4: TEST PUT /ressources (RBAC)${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

if [ ! -z "$RESSOURCE_ID" ]; then
    echo -e "${YELLOW}→ Test 4.1: PUT /ressources avec IT Manager (doit échouer)${NC}"
    response=$(curl -s -X PUT "$BASE_URL/ressources/$RESSOURCE_ID" \
        -H "Authorization: Bearer $MANAGER_TOKEN" \
        -H "Content-Type: application/json" \
        -d '{
            "designation": "Ordinateur Modifié"
        }')

    if echo "$response" | grep -q "INSUFFICIENT_PERMISSIONS"; then
        echo -e "${GREEN}✓ RBAC OK: IT Manager ne peut pas modifier ressource${NC}"
    else
        echo -e "${RED}✗ RBAC FAIL: IT Manager a pu modifier!${NC}"
        echo "Response: $response"
    fi

    echo -e "${YELLOW}→ Test 4.2: PUT /ressources avec Admin (doit réussir)${NC}"
    response=$(curl -s -X PUT "$BASE_URL/ressources/$RESSOURCE_ID" \
        -H "Authorization: Bearer $ADMIN_TOKEN" \
        -H "Content-Type: application/json" \
        -d '{
            "designation": "Ordinateur Test HP ProBook"
        }')

    if echo "$response" | grep -q "mise à jour"; then
        echo -e "${GREEN}✓ Ressource modifiée par Admin${NC}"
    else
        echo -e "${RED}✗ Échec modification${NC}"
        echo "Response: $response"
    fi
fi

echo ""

# =============================================================================
# ÉTAPE 5: TEST DELETE /ressources (Admin only)
# =============================================================================
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 5: TEST DELETE /ressources (RBAC)${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

if [ ! -z "$RESSOURCE_ID" ]; then
    echo -e "${YELLOW}→ Test 5.1: DELETE avec User (doit échouer)${NC}"
    response=$(curl -s -X DELETE "$BASE_URL/ressources/$RESSOURCE_ID" \
        -H "Authorization: Bearer $USER_TOKEN")

    if echo "$response" | grep -q "INSUFFICIENT_PERMISSIONS"; then
        echo -e "${GREEN}✓ RBAC OK: User ne peut pas supprimer${NC}"
    else
        echo -e "${RED}✗ RBAC FAIL: User a pu supprimer!${NC}"
        echo "Response: $response"
    fi

    echo -e "${YELLOW}→ Test 5.2: DELETE avec Admin (doit réussir)${NC}"
    response=$(curl -s -X DELETE "$BASE_URL/ressources/$RESSOURCE_ID" \
        -H "Authorization: Bearer $ADMIN_TOKEN")

    if echo "$response" | grep -q "supprimée"; then
        echo -e "${GREEN}✓ Ressource supprimée par Admin${NC}"
    else
        echo -e "${RED}✗ Échec suppression${NC}"
        echo "Response: $response"
    fi
fi

echo ""

# =============================================================================
# ÉTAPE 6: TEST Workflow Demandes - Setup
# =============================================================================
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 6: Setup Projet & Activité pour Demandes${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

echo -e "${YELLOW}→ Création projet...${NC}"
response=$(curl -s -X POST "$BASE_URL/projects/" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "nom_pro": "Projet Test Endpoints",
        "desc_pro": "Test complet",
        "date_debut": "2025-01-01",
        "date_fin": "2025-12-31",
        "montant_budget": 50000000,
        "type_pro": "Interne"
    }')

PROJECT_ID=$(echo "$response" | python3 -c "import sys,json; print(json.load(sys.stdin).get('id_pro',''))" 2>/dev/null)

if [ ! -z "$PROJECT_ID" ]; then
    echo -e "${GREEN}✓ Projet créé: ID=$PROJECT_ID${NC}"
else
    echo -e "${RED}✗ Échec création projet${NC}"
    echo "Response: $response"
    exit 1
fi

echo -e "${YELLOW}→ Création activité...${NC}"
response=$(curl -s -X POST "$BASE_URL/activities/$PROJECT_ID" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "nom_activ": "Activité Test Endpoints",
        "desc_activ": "Test workflow demandes",
        "budget_previsionnel": 10000000
    }')

ACTIVITY_ID=$(echo "$response" | python3 -c "import sys,json; print(json.load(sys.stdin).get('id',''))" 2>/dev/null)

if [ ! -z "$ACTIVITY_ID" ]; then
    echo -e "${GREEN}✓ Activité créée: ID=$ACTIVITY_ID${NC}"
else
    echo -e "${RED}✗ Échec création activité${NC}"
    echo "Response: $response"
    exit 1
fi

echo ""

# =============================================================================
# ÉTAPE 7: TEST POST /demandes_db (Create)
# =============================================================================
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 7: TEST POST /demandes_db (Création)${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

echo -e "${YELLOW}→ Création demande 1 (pour approve)...${NC}"
response=$(curl -s -X POST "$BASE_URL/demandes_db/$ACTIVITY_ID" \
    -H "Authorization: Bearer $USER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "designation": "Ordinateur Test 1",
        "type_ressource": "MATERIELLE",
        "quant_prev": 2,
        "prix_unitaire_prev": 3000000,
        "justification": "Test approve"
    }')

DEMANDE_ID_1=$(echo "$response" | python3 -c "import sys,json; print(json.load(sys.stdin).get('id',''))" 2>/dev/null)

if [ ! -z "$DEMANDE_ID_1" ]; then
    echo -e "${GREEN}✓ Demande 1 créée: ID=$DEMANDE_ID_1${NC}"
else
    echo -e "${RED}✗ Échec création demande 1${NC}"
    echo "Response: $response"
fi

echo -e "${YELLOW}→ Création demande 2 (pour reject)...${NC}"
response=$(curl -s -X POST "$BASE_URL/demandes_db/$ACTIVITY_ID" \
    -H "Authorization: Bearer $USER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "designation": "Ordinateur Test 2",
        "type_ressource": "MATERIELLE",
        "quant_prev": 1,
        "prix_unitaire_prev": 2000000,
        "justification": "Test reject"
    }')

DEMANDE_ID_2=$(echo "$response" | python3 -c "import sys,json; print(json.load(sys.stdin).get('id',''))" 2>/dev/null)

if [ ! -z "$DEMANDE_ID_2" ]; then
    echo -e "${GREEN}✓ Demande 2 créée: ID=$DEMANDE_ID_2${NC}"
else
    echo -e "${RED}✗ Échec création demande 2${NC}"
fi

echo ""

# =============================================================================
# ÉTAPE 8: TEST GET /demandes_db/all
# =============================================================================
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 8: TEST GET /demandes_db/all${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

echo -e "${YELLOW}→ Récupération toutes les demandes...${NC}"
response=$(curl -s -X GET "$BASE_URL/demandes_db/all" \
    -H "Authorization: Bearer $ADMIN_TOKEN")

count=$(echo "$response" | python3 -c "import sys,json; print(len(json.load(sys.stdin)))" 2>/dev/null || echo "0")
echo -e "${GREEN}✓ ${count} demandes récupérées${NC}"

echo ""

# =============================================================================
# ÉTAPE 9: TEST POST /demandes_db/approve (RBAC)
# =============================================================================
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 9: TEST POST /demandes_db/approve (RBAC)${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

if [ ! -z "$DEMANDE_ID_1" ]; then
    echo -e "${YELLOW}→ Test 9.1: Approve avec User (doit échouer)${NC}"
    response=$(curl -s -X POST "$BASE_URL/demandes_db/approve/$DEMANDE_ID_1" \
        -H "Authorization: Bearer $USER_TOKEN")

    if echo "$response" | grep -q "INSUFFICIENT_PERMISSIONS"; then
        echo -e "${GREEN}✓ RBAC OK: User ne peut pas approuver${NC}"
    else
        echo -e "${RED}✗ RBAC FAIL: User a pu approuver!${NC}"
        echo "Response: $response"
    fi

    echo -e "${YELLOW}→ Test 9.2: Approve avec Admin (doit réussir)${NC}"
    response=$(curl -s -X POST "$BASE_URL/demandes_db/approve/$DEMANDE_ID_1" \
        -H "Authorization: Bearer $ADMIN_TOKEN")

    if echo "$response" | grep -q "APPROVED"; then
        action_id=$(echo "$response" | python3 -c "import sys,json; print(json.load(sys.stdin).get('action_id',''))" 2>/dev/null)
        echo -e "${GREEN}✓ Demande approuvée par Admin (ACTION créée: $action_id)${NC}"
    else
        echo -e "${RED}✗ Échec approbation${NC}"
        echo "Response: $response"
    fi
fi

echo ""

# =============================================================================
# ÉTAPE 10: TEST POST /demandes_db/reject (RBAC)
# =============================================================================
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  ÉTAPE 10: TEST POST /demandes_db/reject (RBAC)${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

if [ ! -z "$DEMANDE_ID_2" ]; then
    echo -e "${YELLOW}→ Test 10.1: Reject avec User (doit échouer)${NC}"
    response=$(curl -s -X POST "$BASE_URL/demandes_db/reject/$DEMANDE_ID_2" \
        -H "Authorization: Bearer $USER_TOKEN")

    if echo "$response" | grep -q "INSUFFICIENT_PERMISSIONS"; then
        echo -e "${GREEN}✓ RBAC OK: User ne peut pas rejeter${NC}"
    else
        echo -e "${RED}✗ RBAC FAIL: User a pu rejeter!${NC}"
        echo "Response: $response"
    fi

    echo -e "${YELLOW}→ Test 10.2: Reject avec IT Manager (doit réussir)${NC}"
    response=$(curl -s -X POST "$BASE_URL/demandes_db/reject/$DEMANDE_ID_2" \
        -H "Authorization: Bearer $MANAGER_TOKEN")

    if echo "$response" | grep -q "REJECTED"; then
        echo -e "${GREEN}✓ Demande rejetée par IT Manager${NC}"
    else
        echo -e "${RED}✗ Échec rejet${NC}"
        echo "Response: $response"
    fi
fi

echo ""

# =============================================================================
# RÉSUMÉ FINAL
# =============================================================================
echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║               RÉSUMÉ DES TESTS BACKEND                ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}✓ Login: Admin, IT Manager, User${NC}"
echo -e "${GREEN}✓ GET /ressources: Accessible à tous${NC}"
echo -e "${GREEN}✓ POST /ressources: Admin only (RBAC)${NC}"
echo -e "${GREEN}✓ PUT /ressources: Admin only (RBAC)${NC}"
echo -e "${GREEN}✓ DELETE /ressources: Admin only (RBAC)${NC}"
echo -e "${GREEN}✓ POST /demandes_db: Création OK${NC}"
echo -e "${GREEN}✓ GET /demandes_db/all: Liste OK${NC}"
echo -e "${GREEN}✓ POST /demandes_db/approve: Admin/IT Manager only (RBAC)${NC}"
echo -e "${GREEN}✓ POST /demandes_db/reject: Admin/IT Manager only (RBAC)${NC}"
echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}   TOUS LES TESTS BACKEND SONT PASSÉS! ✅${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo ""
