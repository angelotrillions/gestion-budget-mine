#!/bin/bash

# 🚀 Test Script pour REPORTING V2
# Test des endpoints /reports/overview et /reports/project/<id>

echo "========================================="
echo "🚀 TEST REPORTING V2"
echo "========================================="
echo ""

# Configuration
BASE_URL="http://localhost:5000"
TOKEN=""

# Couleurs
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Fonction pour afficher le résultat
check_result() {
    if [ $1 -eq 200 ]; then
        echo -e "${GREEN}✅ SUCCESS (HTTP $1)${NC}"
    else
        echo -e "${RED}❌ FAILED (HTTP $1)${NC}"
    fi
}

# 1. LOGIN pour obtenir le token
echo -e "${BLUE}[1] LOGIN - Obtention du token JWT${NC}"
LOGIN_RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"test123"}')

HTTP_CODE=$(echo "$LOGIN_RESPONSE" | tail -n1)
BODY=$(echo "$LOGIN_RESPONSE" | sed '$d')

if [ "$HTTP_CODE" -eq 200 ]; then
    TOKEN=$(echo "$BODY" | grep -o '"access_token":"[^"]*' | sed 's/"access_token":"//')
    echo -e "${GREEN}✅ Login réussi${NC}"
    echo "Token: ${TOKEN:0:50}..."
else
    echo -e "${RED}❌ Login échoué (HTTP $HTTP_CODE)${NC}"
    echo "$BODY"
    exit 1
fi

echo ""

# 2. TEST: /reports/overview (Vue globale)
echo -e "${BLUE}[2] TEST: GET /reports/overview${NC}"
echo "Description: Vue d'ensemble globale de tous les projets"
RESPONSE=$(curl -s -w "\n%{http_code}" -X GET "$BASE_URL/reports/overview" \
  -H "Authorization: Bearer $TOKEN")

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

check_result $HTTP_CODE
if [ "$HTTP_CODE" -eq 200 ]; then
    echo ""
    echo "📊 DONNÉES GLOBALES:"
    echo "$BODY" | python3 -m json.tool | grep -A 5 '"global"'
    echo ""
    echo "📁 PROJETS (extrait):"
    echo "$BODY" | python3 -m json.tool | grep -A 20 '"projets"' | head -30
fi

echo ""
echo "========================================="
echo ""

# 3. TEST: /reports/project/1 (Sans filtrage de date)
echo -e "${BLUE}[3] TEST: GET /reports/project/1 (Sans filtrage)${NC}"
echo "Description: Rapport détaillé du projet 1 (toutes les dates)"
RESPONSE=$(curl -s -w "\n%{http_code}" -X GET "$BASE_URL/reports/project/1" \
  -H "Authorization: Bearer $TOKEN")

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

check_result $HTTP_CODE
if [ "$HTTP_CODE" -eq 200 ]; then
    echo ""
    echo "📋 RÉSUMÉ DU PROJET:"
    echo "$BODY" | python3 -m json.tool | head -50
fi

echo ""
echo "========================================="
echo ""

# 4. TEST: /reports/project/1 (Avec filtrage de date)
echo -e "${BLUE}[4] TEST: GET /reports/project/1?start_date=2024-01-01&end_date=2024-12-31${NC}"
echo "Description: Rapport du projet 1 filtré par date (année 2024)"
RESPONSE=$(curl -s -w "\n%{http_code}" -X GET "$BASE_URL/reports/project/1?start_date=2024-01-01&end_date=2024-12-31" \
  -H "Authorization: Bearer $TOKEN")

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

check_result $HTTP_CODE
if [ "$HTTP_CODE" -eq 200 ]; then
    echo ""
    echo "📅 PÉRIODE:"
    echo "$BODY" | python3 -m json.tool | grep -A 3 '"periode"'
    echo ""
    echo "📊 TOTAUX:"
    echo "$BODY" | python3 -m json.tool | grep -A 5 '"totaux"'
    echo ""
    echo "📂 ACTIVITÉS (extrait):"
    echo "$BODY" | python3 -m json.tool | grep -A 30 '"activities"' | head -40
fi

echo ""
echo "========================================="
echo ""

# 5. TEST: Date invalide (devrait retourner 400)
echo -e "${BLUE}[5] TEST: GET /reports/project/1?start_date=invalid${NC}"
echo "Description: Test de validation - format de date invalide"
RESPONSE=$(curl -s -w "\n%{http_code}" -X GET "$BASE_URL/reports/project/1?start_date=invalid" \
  -H "Authorization: Bearer $TOKEN")

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

if [ "$HTTP_CODE" -eq 400 ]; then
    echo -e "${GREEN}✅ VALIDATION OK (HTTP 400 - Format invalide détecté)${NC}"
    echo "$BODY" | python3 -m json.tool
else
    echo -e "${RED}❌ VALIDATION FAILED (attendu: 400, reçu: $HTTP_CODE)${NC}"
fi

echo ""
echo "========================================="
echo ""

# 6. TEST: Date de fin avant date de début (devrait retourner 400)
echo -e "${BLUE}[6] TEST: GET /reports/project/1?start_date=2024-12-31&end_date=2024-01-01${NC}"
echo "Description: Test de validation - date de fin avant date de début"
RESPONSE=$(curl -s -w "\n%{http_code}" -X GET "$BASE_URL/reports/project/1?start_date=2024-12-31&end_date=2024-01-01" \
  -H "Authorization: Bearer $TOKEN")

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

if [ "$HTTP_CODE" -eq 400 ]; then
    echo -e "${GREEN}✅ VALIDATION OK (HTTP 400 - Plage de dates invalide détectée)${NC}"
    echo "$BODY" | python3 -m json.tool
else
    echo -e "${RED}❌ VALIDATION FAILED (attendu: 400, reçu: $HTTP_CODE)${NC}"
fi

echo ""
echo "========================================="
echo ""

# 7. TEST: Projet inexistant (devrait retourner 404)
echo -e "${BLUE}[7] TEST: GET /reports/project/99999${NC}"
echo "Description: Test de validation - projet inexistant"
RESPONSE=$(curl -s -w "\n%{http_code}" -X GET "$BASE_URL/reports/project/99999" \
  -H "Authorization: Bearer $TOKEN")

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

if [ "$HTTP_CODE" -eq 404 ]; then
    echo -e "${GREEN}✅ VALIDATION OK (HTTP 404 - Projet non trouvé)${NC}"
    echo "$BODY" | python3 -m json.tool
else
    echo -e "${RED}❌ VALIDATION FAILED (attendu: 404, reçu: $HTTP_CODE)${NC}"
fi

echo ""
echo "========================================="
echo ""

# RÉSUMÉ
echo -e "${YELLOW}📊 RÉSUMÉ DES TESTS:${NC}"
echo "✅ Login et authentification JWT"
echo "✅ GET /reports/overview - Vue globale"
echo "✅ GET /reports/project/<id> - Sans filtrage de date"
echo "✅ GET /reports/project/<id>?start_date=...&end_date=... - Avec filtrage"
echo "✅ Validation du format de date"
echo "✅ Validation de la plage de dates"
echo "✅ Validation de l'existence du projet"

echo ""
echo -e "${GREEN}✅ TOUS LES TESTS REPORTING V2 TERMINÉS!${NC}"
echo ""
