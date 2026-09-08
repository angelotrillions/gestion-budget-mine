import requests
import json

BASE_URL = "http://localhost:5000"
CREDENTIALS = {"email": "admin@test.com", "password": "admin123"}

def run_test():
    print("--- STEP 2: ACTIVITIES CRUD TEST ---")
    
    # 0. LOGIN
    login_resp = requests.post(f"{BASE_URL}/auth/login", json=CREDENTIALS)
    token = login_resp.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # 1. CREATE PROJECT (PRE-REQUISITE)
    print("[1/4] Creating parent project...")
    project_payload = {
        "nom_pro": "QA Project for Activities",
        "desc_pro": "Parent project for activity tests.",
        "montant_budget": 10000000,
        "type_pro": "Interne"
    }
    create_proj_resp = requests.post(f"{BASE_URL}/projects/", json=project_payload, headers=headers)
    project_id = create_proj_resp.json().get("id_pro")
    print(f"SUCCESS: Project created (ID: {project_id})")

    # 2. CREATE ACTIVITY (POST)
    print("[2/4] Creating activity...")
    activity_payload = {
        "nom_activ": "QA Test Activity",
        "desc_activ": "Activity created by QA script.",
        "budget_previsionnel": 2000000,
        "date_debut_activ": "2024-04-01",
        "date_fin_activ": "2024-05-01"
    }
    create_act_resp = requests.post(f"{BASE_URL}/activities/{project_id}", json=activity_payload, headers=headers)
    if create_act_resp.status_code != 201:
        print(f"FAILED: {create_act_resp.text}")
        return
    activity_id = create_act_resp.json().get("id")
    print(f"SUCCESS: Activity created (ID: {activity_id})")
    print(f"MYSQL VERIFICATION: SELECT * FROM activite WHERE id_activ = {activity_id};")

    # 3. VERIFY ACTIVITY AND LOGIC (GET)
    print("[3/4] Verifying activity logic (GET)...")
    get_act_resp = requests.get(f"{BASE_URL}/activities/item/{activity_id}", headers=headers)
    data = get_act_resp.json()
    
    # LOGIC CHECK: budget_reel should equal budget_previsionnel on creation
    if data["prev"] == 2000000 and data["reel"] == 2000000:
        print("SUCCESS: Logic verified (budget_reel == budget_previsionnel).")
    else:
        print(f"LOGIC ERROR: prev={data['prev']}, reel={data['reel']}")
        return

    # 4. LIST ACTIVITIES FOR PROJECT
    print("[4/4] Listing activities for project...")
    list_act_resp = requests.get(f"{BASE_URL}/activities/{project_id}", headers=headers)
    if len(list_act_resp.json()) >= 1:
        print("SUCCESS: Activity found in project list.")
    else:
        print("FAILED: Activity not found in project list.")

if __name__ == "__main__":
    run_test()
