import requests
import json

BASE_URL = "http://localhost:5000"
CREDENTIALS = {"email": "admin@test.com", "password": "admin123"}
ACTIVITE_ID = 27 # From previous steps

def run_test():
    print("--- STEP 4: RESOURCE DEMAND CRUD TEST (v2) ---")
    
    # 0. LOGIN
    login_resp = requests.post(f"{BASE_URL}/auth/login", json=CREDENTIALS)
    token = login_resp.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # 1. CREATE DEMAND (POST)
    print("[1/3] Creating resource demand (200,000 Ar)...")
    demand_payload = {
        "designation": "Achat Laptop QA",
        "type_ressource": "MATERIELLE",
        "quant_prev": 1,
        "prix_unitaire_prev": 200000,
        "justification": "Besoin urgent pour tests automatiques"
    }
    # Fix: use /demandes_db/ instead of /demandes/
    create_dmd_resp = requests.post(f"{BASE_URL}/demandes_db/{ACTIVITE_ID}", json=demand_payload, headers=headers)
    if create_dmd_resp.status_code != 201:
        print(f"FAILED: {create_dmd_resp.text}")
        return
    dmd_id = create_dmd_resp.json().get("id")
    print(f"SUCCESS: Demand created (ID: {dmd_id}). Statut: PENDING")

    # 2. APPROVE DEMAND (POST)
    print(f"[2/3] Approving demand {dmd_id}...")
    approve_resp = requests.post(f"{BASE_URL}/demandes_db/approve/{dmd_id}", headers=headers)
    if approve_resp.status_code != 200:
        print(f"FAILED APPROVE: {approve_resp.text}")
        return
    
    final_reel = approve_resp.json().get("budget_reel")
    print(f"SUCCESS: Demand APPROVED. New activity budget: {final_reel}")
    
    # EXPECTED: 1,500,000 (from step 3) - 200,000 = 1,300,000
    if final_reel == 1300000:
        print("SUCCESS: Math logic verified (1,500,000 - 200,000 = 1,300,000).")
    else:
        print(f"MATH ERROR: Expected 1,300,000, but got {final_reel}")

    # 3. TEST REJECT (on a NEW demand)
    print("[3/3] Testing REJECT on a new demand...")
    new_dmd_resp = requests.post(f"{BASE_URL}/demandes_db/{ACTIVITE_ID}", json={
        "designation": "Rejected Item",
        "quant_prev": 1,
        "prix_unitaire_prev": 50000
    }, headers=headers)
    new_dmd_id = new_dmd_resp.json().get("id")
    
    reject_resp = requests.post(f"{BASE_URL}/demandes_db/reject/{new_dmd_id}", headers=headers)
    if reject_resp.status_code == 200:
        print(f"SUCCESS: Demand {new_dmd_id} REJECTED correctly.")
    else:
        print(f"FAILED REJECT: {reject_resp.text}")

if __name__ == "__main__":
    run_test()
