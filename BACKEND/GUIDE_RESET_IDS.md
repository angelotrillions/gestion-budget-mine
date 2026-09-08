# Guide: Reset AUTO_INCREMENT pour IDs consécutifs

## 📌 Quand utiliser ce reset?

### ✅ Cas SAFE (recommandé):
1. **Avant production** - Une seule fois pour nettoyer les tests
2. **Table complètement vide** - Après avoir supprimé tous les projets ET toutes les données liées
3. **Développement/Test** - Pour avoir des IDs propres pendant les tests

### ❌ Cas DANGEREUX (éviter):
1. Il reste des activités, actions, ou dépenses qui référencent des projets
2. Il y a des projets dans la table
3. En production avec des utilisateurs actifs

## 🔧 Comment reset maintenant (test cleanup)?

### Option 1: Reset complet (tout effacer)
```bash
# Connexion MySQL
mysql -u root -p

# Dans MySQL:
USE cedii_db;

-- Fafana TOUT (avec foreign keys)
SET FOREIGN_KEY_CHECKS = 0;
DELETE FROM demanderessource;
DELETE FROM depense;
DELETE FROM action;
DELETE FROM activite;
DELETE FROM projet;
SET FOREIGN_KEY_CHECKS = 1;

-- Reset AUTO_INCREMENT
ALTER TABLE projet AUTO_INCREMENT = 1;
ALTER TABLE activite AUTO_INCREMENT = 1;
ALTER TABLE action AUTO_INCREMENT = 1;
ALTER TABLE depense AUTO_INCREMENT = 1;
ALTER TABLE demanderessource AUTO_INCREMENT = 1;
```

### Option 2: Reset seulement si table vide déjà
```bash
mysql -u root -p cedii_db < reset_auto_increment.sql
```

## 📊 Vérifier le résultat

```sql
-- Voir les AUTO_INCREMENT actuels
SELECT TABLE_NAME, AUTO_INCREMENT
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'cedii_db'
AND TABLE_NAME IN ('projet', 'activite', 'action', 'depense');

-- Voir les données restantes
SELECT COUNT(*) as nb_projets FROM projet;
SELECT COUNT(*) as nb_activites FROM activite;
```

## ⚠️ IMPORTANT: Après le reset

1. Le prochain projet inséré aura ID = 1
2. Les IDs seront consécutifs: 1, 2, 3, 4...
3. Si vous supprimez ID 3, le prochain sera ID 5 (pas 3)
4. Pour re-reset, il faut TOUT effacer à nouveau

## 🎯 Recommandation

**Pour PRODUCTION**: Ne jamais reset après le lancement
**Pour TEST**: Reset une fois avant de commencer les vrais tests
**Actuellement**: Reset maintenant pour nettoyer les ID 1-20 de test
