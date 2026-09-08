#!/bin/bash

BASE_URL="http://localhost:5000"

echo "1. Login admin..."
response=$(curl -s -X POST "$BASE_URL/auth/login" \
    -H "Content-Type: application/json" \
    -d '{"email":"admin@test.com", "password":"admin123"}')

echo "Response:"
echo "$response"
echo ""

ADMIN_TOKEN=$(echo "$response" | grep -o '"access_token": "[^"]*"' | cut -d'"' -f4)
echo "Token: $ADMIN_TOKEN"
echo ""

if [ -z "$ADMIN_TOKEN" ]; then
    echo "ERROR: Token empty!"
    exit 1
fi

echo "2. Creating project..."
response=$(curl -s -X POST "$BASE_URL/projects/" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "nom":"Test Projet",
        "description":"Test",
        "date_debut":"2025-01-01",
        "date_fin":"2025-12-31",
        "montant_budget":10000000,
        "type":"Interne",
        "id_ut":64
    }')

echo "Project response:"
echo "$response"
