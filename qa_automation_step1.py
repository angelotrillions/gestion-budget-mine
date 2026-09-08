import requests
import json
import sys

BASE_URL = "http://localhost:5000"
CREDENTIALS = {"email": "admin@test.com", "password": "admin123"}

def run_test():
    print("--- STEP 1: PROJECT CRUD TEST ---")
    
    # 0. LOGIN
    print("[1/5] Logging in...")
    login_resp = requests.post(f"{BASE_URL}/auth/login", json=CREDENTIALS)
    if login_resp.status_code != 200:
        print(f"FAILED LOGIN: {login_resp.text}")
        return
    token = login_resp.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    print("SUCCESS: Logged in.")

    # 1. CREATE PROJECT (POST)
    print("[2/5] Creating project...")
    project_payload = {
        "nom_pro": "QA Automation Test Project",
        "desc_pro": "This is a test project created by the QA Automation script.",
        "date_debut": "2024-03-01",
        "date_fin": "2024-12-31",
        "montant_budget": 50000000,
        "type_pro": "Interne",
        "statut_pro": "Nouveau"
    }
    create_resp = requests.post(f"{BASE_URL}/projects/", json=project_payload, headers=headers)
    if create_resp.status_code != 201:
        print(f"FAILED CREATE: {create_resp.status_code} - {create_resp.text}")
        return
    project_id = create_resp.json().get("id_pro")
    print(f"SUCCESS: Project created with ID {project_id}.")
    print(f"MYSQL VERIFICATION: SELECT * FROM projet WHERE id_pro = {project_id};")

    # 2. VERIFY CREATION (GET)
    print("[3/5] Verifying project (GET)...")
    get_resp = requests.get(f"{BASE_URL}/projects/{project_id}", headers=headers)
    if get_resp.status_code != 200:
        print(f"FAILED VERIFY: {get_resp.status_code} - {get_resp.text}")
        return
    print("SUCCESS: Project verified.")

    # 3. UPDATE PROJECT (PUT)
    print("[4/5] Updating project (PUT)...")
    update_payload = {"nom_pro": "QA Automation Test Project - UPDATED"}
    update_resp = requests.put(f"{BASE_URL}/projects/{project_id}", json=update_payload, headers=headers)
    if update_resp.status_code != 200:
        print(f"FAILED UPDATE: {update_resp.status_code} - {update_resp.text}")
        return
    print(f"SUCCESS: Project updated.")
    print(f"MYSQL VERIFICATION: SELECT nom_pro FROM projet WHERE id_pro = {project_id};")

    # 4. DELETE PROJECT (DELETE)
    print("[5/5] Deleting project (DELETE)...")
    delete_resp = requests.delete(f"{BASE_URL}/projects/{project_id}", headers=headers)
    if delete_resp.status_code != 200:
        print(f"FAILED DELETE: {delete_resp.status_code} - {delete_resp.text}")
        return
    print("SUCCESS: Project deleted.")
    print(f"MYSQL VERIFICATION: SELECT COUNT(*) FROM projet WHERE id_pro = {project_id}; (Should be 0)")

if __name__ == "__main__":
    run_test()
