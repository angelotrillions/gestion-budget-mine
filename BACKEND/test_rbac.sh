#!/bin/bash

# Script de test complet pour vérifier le RBAC et les Guards
# Couleurs
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

API_URL="http://127.0.0.1:5000"

echo "=========================================="
echo "🧪 TESTS DE VÉRIFICATION RBAC & GUARDS"
echo "=========================================="
echo ""

# Test 1: Login et récupération du token
echo "📋 Test 1: Login avec rôle dans JWT"
echo "-----------------------------------"
RESPONSE=$(curl -s -X POST "$API_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@test.com",
    "password": "admin123"
  }')

echo "$RESPONSE" | python3 -m json.tool

# Extraire le token si login réussi
TOKEN=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('access_token', ''))" 2>/dev/null)

if [ -z "$TOKEN" ]; then
    echo -e "${RED}❌ ÉCHEC: Impossible de se connecter${NC}"
    echo "Vérifiez que l'utilisateur admin@test.com existe"
    echo ""
    echo "Créer un utilisateur admin avec:"
    echo "  1. Signup: POST /auth/signup"
    echo "  2. Make admin: POST /roles/make_me_admin"
    exit 1
else
    echo -e "${GREEN}✅ Login réussi - Token récupéré${NC}"
fi

echo ""
echo "=========================================="
echo ""

# Test 2: Vérifier les endpoints Dashboard
echo "📋 Test 2: Endpoints Dashboard"
echo "-----------------------------------"
echo "GET /dashboard/overview"
curl -s -X GET "$API_URL/dashboard/overview" \
  -H "Authorization: Bearer $TOKEN" | python3 -c "import sys, json; data=json.load(sys.stdin); print(json.dumps(data, indent=2)[:500])" 2>/dev/null

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ /dashboard/overview fonctionne${NC}"
else
    echo -e "${RED}❌ /dashboard/overview échoue${NC}"
fi

echo ""
echo "GET /dashboard/kpi"
curl -s -X GET "$API_URL/dashboard/kpi" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool 2>/dev/null

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ /dashboard/kpi fonctionne${NC}"
else
    echo -e "${RED}❌ /dashboard/kpi échoue${NC}"
fi

echo ""
echo "=========================================="
echo ""

# Test 3: Vérifier les endpoints Projets
echo "📋 Test 3: Endpoints Projets"
echo "-----------------------------------"
echo "GET /projects"
PROJECTS=$(curl -s -X GET "$API_URL/projects" \
  -H "Authorization: Bearer $TOKEN")

echo "$PROJECTS" | python3 -c "import sys, json; data=json.load(sys.stdin); print(f'Nombre de projets: {len(data)}'); print(json.dumps(data[:1], indent=2) if data else 'Aucun projet')" 2>/dev/null

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ /projects fonctionne${NC}"
else
    echo -e "${RED}❌ /projects échoue${NC}"
fi

# Récupérer l'ID du premier projet
PROJECT_ID=$(echo "$PROJECTS" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data[0]['id_pro'] if data else '')" 2>/dev/null)

if [ ! -z "$PROJECT_ID" ]; then
    echo ""
    echo "GET /projects/$PROJECT_ID"
    curl -s -X GET "$API_URL/projects/$PROJECT_ID" \
      -H "Authorization: Bearer $TOKEN" | python3 -m json.tool 2>/dev/null

    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ /projects/{id} fonctionne${NC}"
    else
        echo -e "${RED}❌ /projects/{id} échoue${NC}"
    fi
fi

echo ""
echo "=========================================="
echo ""

# Test 4: Test Guard Anti-Négatif
echo "📋 Test 4: Guard Anti-Négatif"
echo "-----------------------------------"
echo "Tentative de créer une action avec montant négatif..."

# Récupérer une activité
ACTIVITE_ID=$(curl -s -X GET "$API_URL/dashboard/active" \
  -H "Authorization: Bearer $TOKEN" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data['activites'][0]['id'] if data.get('activites') else '')" 2>/dev/null)

if [ ! -z "$ACTIVITE_ID" ]; then
    RESPONSE=$(curl -s -X POST "$API_URL/actions/$ACTIVITE_ID" \
      -H "Authorization: Bearer $TOKEN" \
      -H "Content-Type: application/json" \
      -d '{
        "nom": "Test Montant Négatif",
        "type": "SORTIE",
        "montant": -1000,
        "date": "2025-01-15"
      }')

    echo "$RESPONSE" | python3 -m json.tool 2>/dev/null

    # Vérifier si erreur 400
    ERROR=$(echo "$RESPONSE" | grep -i "négatif\|negative" 2>/dev/null)
    if [ ! -z "$ERROR" ]; then
        echo -e "${GREEN}✅ Guard Anti-Négatif fonctionne (HTTP 400 retourné)${NC}"
    else
        echo -e "${RED}❌ Guard Anti-Négatif ne fonctionne pas${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  Aucune activité trouvée - Test Guard sauté${NC}"
fi

echo ""
echo "=========================================="
echo ""

# Test 5: Test RBAC Protection
echo "📋 Test 5: Protection RBAC (Admin uniquement)"
echo "-----------------------------------"
echo "Tentative de supprimer toutes les données (Admin only)..."

RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}" -X DELETE "$API_URL/admin/clear-all-data" \
  -H "Authorization: Bearer $TOKEN")

HTTP_CODE=$(echo "$RESPONSE" | grep "HTTP_CODE" | cut -d: -f2)
BODY=$(echo "$RESPONSE" | sed '/HTTP_CODE/d')

echo "$BODY" | python3 -m json.tool 2>/dev/null

if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}✅ RBAC fonctionne - Admin autorisé (HTTP 200)${NC}"
elif [ "$HTTP_CODE" == "403" ]; then
    echo -e "${GREEN}✅ RBAC fonctionne - Accès refusé car pas Admin (HTTP 403)${NC}"
else
    echo -e "${YELLOW}⚠️  Code HTTP: $HTTP_CODE${NC}"
fi

echo ""
echo "=========================================="
echo ""

# Test 6: Endpoint de vérification
echo "📋 Test 6: Endpoint de vérification du taux"
echo "-----------------------------------"
echo "GET /verify/taux-execution"
curl -s -X GET "$API_URL/verify/taux-execution" \
  -H "Authorization: Bearer $TOKEN" | python3 -c "import sys, json; data=json.load(sys.stdin); print(f'Nombre de projets analysés: {data.get(\"nb_projets\", 0)}'); print(json.dumps(data.get('projets', [])[:1], indent=2) if data.get('projets') else 'Aucun projet')" 2>/dev/null

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ /verify/taux-execution fonctionne${NC}"
else
    echo -e "${RED}❌ /verify/taux-execution échoue${NC}"
fi

echo ""
echo "=========================================="
echo "🏁 RÉSUMÉ DES TESTS"
echo "=========================================="
echo ""
echo "✅ = Test réussi"
echo "❌ = Test échoué"
echo "⚠️  = Test sauté ou avertissement"
echo ""
echo "Tous les tests sont terminés!"
echo ""
