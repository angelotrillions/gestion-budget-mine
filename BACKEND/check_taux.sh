#!/bin/bash

# Script pour vérifier le taux d'exécution via l'API
# Usage: ./check_taux.sh <token>

TOKEN=$1

if [ -z "$TOKEN" ]; then
    echo "❌ Usage: ./check_taux.sh <your_jwt_token>"
    echo ""
    echo "Pour obtenir le token:"
    echo "1. Connectez-vous au frontend"
    echo "2. Ouvrez la console du navigateur (F12)"
    echo "3. Tapez: localStorage.getItem('access_token')"
    echo "4. Copiez le token et relancez: ./check_taux.sh <token>"
    exit 1
fi

echo "🔍 Vérification du taux d'exécution..."
echo ""

curl -s -X GET "http://127.0.0.1:5000/verify/taux-execution" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" | python3 -m json.tool

echo ""
echo "✅ Vérification terminée!"
