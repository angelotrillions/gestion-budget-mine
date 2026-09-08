import requests
import json

BASE_URL = "http://localhost:5000"
CREDENTIALS = {"email": "admin@test.com", "password": "admin123"}
ACTIVITE_ID = 27 # From Step 2

def run_test():
    print("--- STEP 3: ACTIONS/DÉPENSES MATH TEST ---")
    
    # 0. LOGIN
    login_resp = requests.post(f"{BASE_URL}/auth/login", json=CREDENTIALS)
    token = login_resp.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # 1. CHECK INITIAL BUDGET
    print(f"[1/4] Checking initial budget for activity {ACTIVITE_ID}...")
    get_act = requests.get(f"{BASE_URL}/activities/item/{ACTIVITE_ID}", headers=headers)
    initial_reel = get_act.json()["reel"]
    print(f"Initial budget_reel: {initial_reel}")

    # 2. CREATE SORTIE ACTION (POST)
    print("[2/4] Creating SORTIE action (500,000 Ar)...")
    action_payload = {
        "nom": "Achat fournitures bureau",
        "description": "Papier, stylos, classeurs",
        "type": "SORTIE",
        "montant": 500000,
        "categorie": "ACHAT",
        "date": "2024-04-10"
    }
    create_action_resp = requests.post(f"{BASE_URL}/actions/{ACTIVITE_ID}", json=action_payload, headers=headers)
    if create_action_resp.status_code != 201:
        print(f"FAILED: {create_action_resp.text}")
        return
    
    action_id = create_action_resp.json().get("id")
    new_reel_from_resp = create_action_resp.json().get("reel")
    print(f"SUCCESS: Action created (ID: {action_id}). New budget_reel reported: {new_reel_from_resp}")
    print(f"MYSQL VERIFICATION (Action): SELECT * FROM action WHERE id_action = {action_id};")
    print(f"MYSQL VERIFICATION (Depense): SELECT * FROM depense WHERE id_action = {action_id};")

    # 3. VERIFY MATH (GET)
    print("[3/4] Verifying math logic in database (GET)...")
    get_act_final = requests.get(f"{BASE_URL}/activities/item/{ACTIVITE_ID}", headers=headers)
    final_reel = get_act_final.json()["reel"]
    
    expected_reel = initial_reel - 500000
    if final_reel == expected_reel:
        print(f"SUCCESS: Math is correct! {initial_reel} - 500,000 = {final_reel}")
    else:
        print(f"MATH ERROR: Expected {expected_reel}, but got {final_reel}")
        return

    # 4. VERIFY DEPENSE TABLE
    print("[4/4] Verifying sync with Dépenses table...")
    # This is implicitly verified by the backend logic, but we can check via actions stats
    stats_resp = requests.get(f"{BASE_URL}/actions/stats/{ACTIVITE_ID}", headers=headers)
    stats = stats_resp.json()
    if stats["total_sorties"] == 500000:
        print("SUCCESS: Dépenses sync verified.")
    else:
        print(f"SYNC ERROR: total_sorties={stats['total_sorties']}")

if __name__ == "__main__":
    run_test()
