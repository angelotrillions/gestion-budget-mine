#!/bin/bash
# =============================================================================
# Setup Test Users via API
# =============================================================================

BASE_URL="http://localhost:5000"
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║        SETUP TEST USERS - Via API                     ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
echo ""

# Fonction pour créer un utilisateur
create_user() {
    local email=$1
    local password=$2
    local nom=$3
    local prenom=$4

    echo -e "${BLUE}→ Création: $email${NC}"

    response=$(curl -s -X POST "$BASE_URL/auth/signup" \
        -H "Content-Type: application/json" \
        -d "{\"email\":\"$email\", \"password\":\"$password\", \"nom\":\"$nom\", \"prenom\":\"$prenom\"}")

    user_id=$(echo $response | grep -o '"id":[0-9]*' | sed 's/"id"://')

    if [ ! -z "$user_id" ]; then
        echo -e "${GREEN}✓ Utilisateur créé: ID=$user_id${NC}"
        return 0
    else
        if echo $response | grep -q "existe déjà"; then
            echo -e "${GREEN}✓ Utilisateur existe déjà${NC}"
            return 0
        else
            echo -e "${RED}✗ Échec création: $response${NC}"
            return 1
        fi
    fi
}

# Créer Admin
create_user "admin@test.com" "admin123" "Admin" "System"
ADMIN_ID=$?

# Créer IT Manager
create_user "manager@test.com" "manager123" "Manager" "IT"
MANAGER_ID=$?

# Créer User
create_user "user@test.com" "user123" "User" "Test"
USER_ID=$?

# Maintenant, mettre à jour les rôles manuellement via Python
echo ""
echo -e "${BLUE}→ Mise à jour des rôles...${NC}"

./.venv/bin/python3 << 'EOF'
from app import app
from database import db
from models import Utilisateur, Role

with app.app_context():
    # Admin
    admin = Utilisateur.query.filter_by(email_ut="admin@test.com").first()
    if admin:
        role = Role.query.filter_by(id_ut=admin.id_ut).first()
        if role:
            role.nom_role = "Admin"
            role.description = "Administrateur système"
        else:
            role = Role(nom_role="Admin", description="Administrateur système", id_ut=admin.id_ut)
            db.session.add(role)
        print(f"✓ Rôle Admin assigné à {admin.email_ut}")

    # IT Manager
    manager = Utilisateur.query.filter_by(email_ut="manager@test.com").first()
    if manager:
        role = Role.query.filter_by(id_ut=manager.id_ut).first()
        if role:
            role.nom_role = "IT Manager"
            role.description = "Gestionnaire IT"
        else:
            role = Role(nom_role="IT Manager", description="Gestionnaire IT", id_ut=manager.id_ut)
            db.session.add(role)
        print(f"✓ Rôle IT Manager assigné à {manager.email_ut}")

    # User
    user = Utilisateur.query.filter_by(email_ut="user@test.com").first()
    if user:
        role = Role.query.filter_by(id_ut=user.id_ut).first()
        if role:
            role.nom_role = "User"
            role.description = "Utilisateur standard"
        else:
            role = Role(nom_role="User", description="Utilisateur standard", id_ut=user.id_ut)
            db.session.add(role)
        print(f"✓ Rôle User assigné à {user.email_ut}")

    db.session.commit()
EOF

echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  UTILISATEURS DE TEST CRÉÉS!${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo ""
echo "Comptes disponibles:"
echo "  • Admin:      admin@test.com / admin123"
echo "  • IT Manager: manager@test.com / manager123"
echo "  • User:       user@test.com / user123"
echo ""
