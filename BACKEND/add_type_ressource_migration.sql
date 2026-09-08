-- Migration manuelle: Hanampy type_ressource field
-- Mihazakazaka ity SQL ity raha tsy afaka mampiasa flask db migrate

USE cedii_db;

-- 1. Jereo raha efa misy ny column
SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_DEFAULT
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'cedii_db'
  AND TABLE_NAME = 'demanderessource'
  AND COLUMN_NAME = 'type_ressource';

-- 2. Raha tsy mbola misy, ampiana
-- (efa misy izy araka ny verification teo aloha, fa tsy ampy ary)

-- 3. Ovaina ny default value raha ilaina
ALTER TABLE demanderessource
MODIFY COLUMN type_ressource VARCHAR(32) DEFAULT 'MATERIELLE';

-- 4. Update ny demandes efa misy (raha ilaina)
-- UPDATE demanderessource SET type_ressource = 'MATERIELLE' WHERE type_ressource IS NULL;

-- 5. Verification
SELECT 'Migration OK: type_ressource field exists' AS status;
SELECT COUNT(*) AS total_demandes,
       COUNT(DISTINCT type_ressource) AS distinct_types
FROM demanderessource;
