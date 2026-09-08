-- ============================================
-- RESET DATABASE POUR PRODUCTION
-- A exécuter UNE SEULE FOIS avant utilisation officielle
-- ============================================

-- 1. Fafana ny test data rehetra (ordre important: zaza -> ray)
SET FOREIGN_KEY_CHECKS = 0;

DELETE FROM demanderessource;
DELETE FROM depense;
DELETE FROM action;
DELETE FROM activite;
DELETE FROM projet;
DELETE FROM utilisateur WHERE id_ut > 1; -- Mitahiry admin fotsiny

SET FOREIGN_KEY_CHECKS = 1;

-- 2. Reset AUTO_INCREMENT ho 1
ALTER TABLE projet AUTO_INCREMENT = 1;
ALTER TABLE activite AUTO_INCREMENT = 1;
ALTER TABLE action AUTO_INCREMENT = 1;
ALTER TABLE depense AUTO_INCREMENT = 1;
ALTER TABLE demanderessource AUTO_INCREMENT = 1;
ALTER TABLE utilisateur AUTO_INCREMENT = 2; -- Satria misy admin déjà

-- 3. Verify
SELECT 'Reset complete!' AS status;
SELECT TABLE_NAME, AUTO_INCREMENT 
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = 'cedii_db' 
AND TABLE_NAME IN ('projet', 'activite', 'action', 'depense', 'demanderessource', 'utilisateur');
