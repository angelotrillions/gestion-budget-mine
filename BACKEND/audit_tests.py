import requests

BASE_URL = "http://localhost:5000"

def login(email, password):
    res = requests.post(f"{BASE_URL}/auth/login", json={"email": email, "password": password})
    return res.json().get("access_token")

# 1. Login users
admin_token = login("admin@test.com", "admin123")
print("Admin token:", "OK" if admin_token else "FAIL")

user_token = login("user@test.com", "user123")
print("User token:", "OK" if user_token else "FAIL")

# 2. Test GET /ressources (Requires RBAC? Let's see)
res = requests.get(f"{BASE_URL}/ressources", headers={"Authorization": f"Bearer {user_token}"})
print("GET /ressources with user:", res.status_code, res.json())

# 3. Test POST /ressources with user (should fail)
res = requests.post(f"{BASE_URL}/ressources", headers={"Authorization": f"Bearer {user_token}"}, json={"designation": "Test"})
print("POST /ressources with user (should fail):", res.status_code)

# 4. Test POST /ressources with admin (should succeed)
res = requests.post(f"{BASE_URL}/ressources", headers={"Authorization": f"Bearer {admin_token}"}, json={"designation": "Test Admin", "type_ressource": "MATERIELLE", "catalogue": "Test", "unite": "u"})
print("POST /ressources with admin (should succeed):", res.status_code, res.json())

# 5. Create project
res = requests.post(f"{BASE_URL}/projects/", headers={"Authorization": f"Bearer {admin_token}"}, json={"nom_pro": "Projet de Test", "montant_budget": 1000})
print("POST /projects with admin:", res.status_code, res.json())
