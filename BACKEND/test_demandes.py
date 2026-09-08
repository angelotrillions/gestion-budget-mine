import requests

BASE_URL = "http://localhost:5000"

def login(email, password):
    res = requests.post(f"{BASE_URL}/auth/login", json={"email": email, "password": password})
    return res.json().get("access_token")

admin_token = login("admin@test.com", "admin123")

# 1. Create project
res = requests.post(f"{BASE_URL}/projects/", headers={"Authorization": f"Bearer {admin_token}"}, json={"nom_pro": "Projet Demandes", "montant_budget": 5000000})
if res.status_code != 201:
    print("Failed to create project", res.status_code, res.text)
    exit(1)
id_pro = res.json()["id_pro"]
print("Created project:", id_pro)

# 2. Create activity
res = requests.post(f"{BASE_URL}/activities/{id_pro}", headers={"Authorization": f"Bearer {admin_token}"}, json={"id_pro": id_pro, "nom_activ": "Activité Test", "budget_previsionnel": 2000000, "budget_reel": 2000000})
if res.status_code != 201:
    print("Failed to create activity", res.status_code, res.text)
    exit(1)
id_activ = res.json()["id"]
print("Created activity:", id_activ)

# 3. Create demande
res = requests.post(f"{BASE_URL}/demandes_db/{id_activ}", headers={"Authorization": f"Bearer {admin_token}"}, json={"designation": "Laptop", "quant_prev": 1, "prix_unitaire_prev": 1000000, "type_ressource": "MATERIELLE"})
if res.status_code != 201:
    print("Failed to create demande", res.status_code, res.text)
    exit(1)
id_dmd = res.json()["id"]
print("Created demande:", id_dmd)

# 4. Approve demande
res = requests.post(f"{BASE_URL}/demandes_db/approve/{id_dmd}", headers={"Authorization": f"Bearer {admin_token}"})
if res.status_code != 200:
    print("Failed to approve demande", res.status_code, res.text)
    exit(1)
print("Approved demande successfully")

# 5. Check budget
res = requests.get(f"{BASE_URL}/projects/{id_pro}", headers={"Authorization": f"Bearer {admin_token}"})
print("Project stats:", res.json())
