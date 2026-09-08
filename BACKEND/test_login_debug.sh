#!/bin/bash

echo "Testing login..."
response=$(curl -s -X POST "http://localhost:5000/auth/login" \
    -H "Content-Type: application/json" \
    -d '{"email":"admin@test.com", "password":"admin123"}')

echo "Full Response:"
echo "$response"
echo ""

token=$(echo "$response" | grep -o '"access_token": "[^"]*"' | cut -d'"' -f4)
echo "Token extracted:"
echo "$token"
echo ""

if [ -z "$token" ]; then
    echo "ERROR: Token is empty!"
else
    echo "Token length: ${#token}"
fi
