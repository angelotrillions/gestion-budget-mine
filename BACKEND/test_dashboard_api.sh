#!/bin/bash
# Test Dashboard API

echo "=== TEST DASHBOARD API ==="
echo ""

# Login
echo "1. Login..."
TOKEN=$(curl -s http://127.0.0.1:5000/auth/login \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@cedii.mg","password":"admin"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

if [ -z "$TOKEN" ]; then
  echo "✗ Login FAILED"
  exit 1
fi

echo "✓ Login OK"
echo "Token: ${TOKEN:0:40}..."
echo ""

# Test endpoints
echo "2. Test /dashboard/overview"
curl -s http://127.0.0.1:5000/dashboard/overview \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
echo ""

echo "3. Test /dashboard/kpi"
curl -s http://127.0.0.1:5000/dashboard/kpi \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
echo ""

echo "=== TEST FINI ==="
