import requests
import json
import sys

BASE_URL = "http://127.0.0.1:5000"

def login(email, password):
    url = f"{BASE_URL}/auth/login"
    payload = {"email": email, "password": password}
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()["access_token"]
    except Exception as e:
        print(f"❌ Login failed for {email}: {e}")
        if response.text:
            print(f"   Response: {response.text}")
        sys.exit(1)

def create_project(token):
    url = f"{BASE_URL}/projects/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "nom_pro": "Projet Test End-to-End V2",
        "desc_pro": "Projet créé par script de test complet",
        "responsable_nom": "Jean Testeur",
        "statut_pro": "EN_COURS",
        "date_debut": "2025-01-01",
        "date_fin": "2025-12-31",
        "montant_budget": 100000000,
        "type_pro": "Interne"
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 201:
        data = response.json()
        print(f"✅ Projet créé: ID {data['id']}")
        return data['id']
    else:
        print(f"❌ Erreur création projet: {response.text}")
        sys.exit(1)

def create_activity(token, project_id):
    url = f"{BASE_URL}/activities/{project_id}"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "nom_activ": "Activité Principale Test",
        "desc_activ": "Description activité test",
        "budget_previsionnel": 50000000,
        "date_debut_activ": "2025-02-01",
        "date_fin_activ": "2025-06-30"
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 201:
        data = response.json()
        print(f"✅ Activité créée: ID {data['id']}")
        return data['id']
    else:
        print(f"❌ Erreur création activité: {response.text}")
        sys.exit(1)

def create_ressource(token):
    url = f"{BASE_URL}/ressources/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "designation": "Laptop Dell XPS Test",
        "catalogue": "MATERIELLE",
        "unite": "pièce",
        "duree_vie_estim": 48
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 201:
        data = response.json()
        print(f"✅ Ressource catalogue créée: ID {data['id']}")
        return data['id']
    else:
        # Si elle existe déjà, ce n'est pas grave
        print(f"ℹ️ Note sur ressource: {response.text}")
        return None

def create_demande(token, activity_id, ressource_id=None):
    url = f"{BASE_URL}/demandes_db/{activity_id}"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "designation": "Besoin Laptop Urgent",
        "type_ressource": "MATERIELLE",
        "quant_prev": 2,
        "prix_unitaire_prev": 5000000,
        "justification": "Pour les devs",
        "id_ress": ressource_id
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 201:
        data = response.json()
        print(f"✅ Demande créée: ID {data['id']} (Total: {data['total_prev']})")
        return data['id']
    else:
        print(f"❌ Erreur création demande: {response.text}")
        sys.exit(1)

def approve_demande(token, demande_id):
    url = f"{BASE_URL}/demandes_db/approve/{demande_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Demande approuvée: ID {demande_id}")
        print(f"   -> Action ID: {data.get('action_id')}")
        print(f"   -> Depense ID: {data.get('depense_id')}")
        print(f"   -> Nouveau Budget Réel Activité: {data.get('budget_reel')}")
        return True
    else:
        print(f"❌ Erreur approbation: {response.text}")
        return False

def reject_demande(token, demande_id):
    url = f"{BASE_URL}/demandes_db/reject/{demande_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(url, headers=headers)
    if response.status_code == 200:
        print(f"✅ Demande rejetée: ID {demande_id}")
        return True
    else:
        print(f"❌ Erreur rejet: {response.text}")
        return False

def update_demande(token, demande_id):
    url = f"{BASE_URL}/demandes_db/update/{demande_id}"
    headers = {"Authorization": f"Bearer {token}"}
    # On change la quantité de 2 à 3
    payload = {
        "quant_prev": 3,
        "justification": "Mise à jour quantité (3 au lieu de 2)"
    }
    response = requests.put(url, headers=headers, json=payload)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Demande mise à jour: ID {demande_id}")
        print(f"   -> Nouveau Total Prévu: {data.get('total_prev')}")
        return True
    else:
        print(f"❌ Erreur mise à jour: {response.text}")
        return False

def main():
    print("🚀 Démarrage du script de population de données complètes...")
    
    # 1. Login Admin
    token = login("admin@test.com", "admin123")
    print(f"🔑 Token Admin récupéré")

    # 2. Création Projet
    proj_id = create_project(token)

    # 3. Création Activité
    activ_id = create_activity(token, proj_id)

    # 4. Création Ressource Catalogue
    ress_id = create_ressource(token)

    # 5. Workflow complet : Demande -> Approve
    print("\n--- TEST 1: Workflow Standard (Approve) ---")
    dmd1_id = create_demande(token, activ_id, ress_id)
    approve_demande(token, dmd1_id)

    # 6. Workflow : Demande -> Reject -> Update (Reset to Pending) -> Approve
    print("\n--- TEST 2: Workflow Complexe (Reject -> Update -> Approve) ---")
    dmd2_id = create_demande(token, activ_id, ress_id)
    reject_demande(token, dmd2_id)
    
    print("   ... Mise à jour de la demande rejetée (doit repasser en PENDING) ...")
    update_demande(token, dmd2_id)
    
    print("   ... Approbation finale de la demande mise à jour ...")
    approve_demande(token, dmd2_id)

    # 7. Workflow : Demande -> Approve -> Update (Impact Budget)
    print("\n--- TEST 3: Modification après Approbation (Impact Financier) ---")
    dmd3_id = create_demande(token, activ_id, ress_id)
    approve_demande(token, dmd3_id)
    print("   ... Modification quantité (x2 -> x3) sur demande approuvée ...")
    update_demande(token, dmd3_id)

    print("\n✨ Terminé! Vérifiez votre base de données MySQL.")
    print(f"👉 Projet ID: {proj_id}")
    print(f"👉 Activité ID: {activ_id}")
    print(f"👉 Demandes IDs: {dmd1_id}, {dmd2_id}, {dmd3_id}")

if __name__ == "__main__":
    main()
