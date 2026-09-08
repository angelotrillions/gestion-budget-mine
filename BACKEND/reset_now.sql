-- ============================================
-- RESET COMPLET - Test Cleanup
-- Exécuter maintenant pour nettoyer les IDs de test
-- ============================================

USE cedii_db;

-- 1. Fafana ny test data rehetra (ordre zaza → ray)
SET FOREIGN_KEY_CHECKS = 0;

DELETE FROM demanderessource;
DELETE FROM depense;
DELETE FROM action;
DELETE FROM activite;
DELETE FROM projet;

SET FOREIGN_KEY_CHECKS = 1;

-- 2. Reset AUTO_INCREMENT ho 1
ALTER TABLE projet AUTO_INCREMENT = 1;
ALTER TABLE activite AUTO_INCREMENT = 1;
ALTER TABLE action AUTO_INCREMENT = 1;
ALTER TABLE depense AUTO_INCREMENT = 1;
ALTER TABLE demanderessource AUTO_INCREMENT = 1;

-- 3. Verify
SELECT '✅ Reset complete!' AS status;
SELECT 'Prochain projet aura ID = 1' AS info;

-- 4. Afficher les AUTO_INCREMENT actuels
SELECT TABLE_NAME, AUTO_INCREMENT
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'cedii_db'
AND TABLE_NAME IN ('projet', 'activite', 'action', 'depense', 'demanderessource')
ORDER BY TABLE_NAME;

-- 5. Vérifier que les tables sont vides
SELECT
  (SELECT COUNT(*) FROM projet) as nb_projets,
  (SELECT COUNT(*) FROM activite) as nb_activites,
  (SELECT COUNT(*) FROM action) as nb_actions,
  (SELECT COUNT(*) FROM depense) as nb_depenses,
  (SELECT COUNT(*) FROM demanderessource) as nb_demandes;
