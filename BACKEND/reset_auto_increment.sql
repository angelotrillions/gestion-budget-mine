-- ============================================
-- RESET AUTO_INCREMENT - À utiliser avec PRÉCAUTION
-- ============================================

-- IMPORTANT: N'exécuter QUE si la table est VIDE ou pour nettoyage complet

-- Reset projet (seulement si table vide ou après DELETE ALL)
ALTER TABLE projet AUTO_INCREMENT = 1;

-- Si vous voulez reset aussi les autres tables:
ALTER TABLE activite AUTO_INCREMENT = 1;
ALTER TABLE action AUTO_INCREMENT = 1;
ALTER TABLE depense AUTO_INCREMENT = 1;
ALTER TABLE demanderessource AUTO_INCREMENT = 1;

-- Vérifier le résultat
SELECT TABLE_NAME, AUTO_INCREMENT
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'cedii_db'
AND TABLE_NAME IN ('projet', 'activite', 'action', 'depense', 'demanderessource');

SELECT 'AUTO_INCREMENT reset complete!' AS status;
