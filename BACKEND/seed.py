from app import app, db # Assuming app is initialized in app.py
from models import Utilisateur, Role # Import your models
from werkzeug.security import generate_password_hash # If set_password isn't used, manually hash

def seed_users():
    with app.app_context():
        print("Starting seeding process...")

        admin_email = "emailvaovao@example.com"
        admin_password = "admin123"
        admin_role_name = "ADMIN"

        # Check if admin user already exists
        admin_user = Utilisateur.query.filter_by(email_ut=admin_email).first()

        if admin_user:
            print(f"User '{admin_email}' already exists. Skipping creation.")
            # Optionally, update their role to ADMIN if it's not already
            admin_role = Role.query.filter_by(id_ut=admin_user.id_ut).first()
            if not admin_role or admin_role.nom_role != admin_role_name:
                if admin_role:
                    admin_role.nom_role = admin_role_name
                    print(f"Updated role for '{admin_email}' to {admin_role_name}.")
                else:
                    new_admin_role = Role(nom_role=admin_role_name, id_ut=admin_user.id_ut)
                    db.session.add(new_admin_role)
                    print(f"Assigned role {admin_role_name} to existing user '{admin_email}'.")
                db.session.commit()
        else:
            print(f"User '{admin_email}' does not exist. Creating new admin user...")
            
            # Create the new admin user
            new_admin = Utilisateur(
                nom_ut="Admin",
                prenom_ut="User",
                email_ut=admin_email
            )
            new_admin.set_password(admin_password) # Use the set_password method
            db.session.add(new_admin)
            db.session.flush() # Flush to get id_ut before committing

            # Create the role for the new admin user
            admin_role = Role(nom_role=admin_role_name, id_ut=new_admin.id_ut)
            db.session.add(admin_role)
            db.session.commit()
            print(f"Successfully created admin user: {admin_email} with role {admin_role_name}")

        print("Seeding process finished.")

if __name__ == "__main__":
    seed_users()
