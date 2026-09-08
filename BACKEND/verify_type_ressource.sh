#!/bin/bash
# Script hanandramana raha tafiditra tsara ny type_ressource

echo "=========================================="
echo "VERIFICATION TYPE_RESSOURCE"
echo "=========================================="
echo ""

echo "1. Mizaha ny table structure:"
echo "----------------------------"
mariadb -u cedii_user -pstrong_pass cedii_db -e "DESCRIBE demanderessource;" | grep "type_ressource"
echo ""

echo "2. Demandes farany (10):"
echo "----------------------------"
mariadb -u cedii_user -pstrong_pass cedii_db -e "
SELECT
  id_dmdRess AS ID,
  LEFT(designation, 40) AS Designation,
  type_ressource AS Type,
  statut AS Statut
FROM demanderessource
ORDER BY id_dmdRess DESC
LIMIT 10;"
echo ""

echo "3. Comptage par type:"
echo "----------------------------"
mariadb -u cedii_user -pstrong_pass cedii_db -e "
SELECT
  type_ressource AS 'Type Ressource',
  COUNT(*) AS 'Nombre'
FROM demanderessource
GROUP BY type_ressource
ORDER BY COUNT(*) DESC;"
echo ""

echo "=========================================="
echo "RÉSUMÉ"
echo "=========================================="
TOTAL=$(mariadb -u cedii_user -pstrong_pass cedii_db -s -N -e "SELECT COUNT(*) FROM demanderessource;")
WITH_TYPE=$(mariadb -u cedii_user -pstrong_pass cedii_db -s -N -e "SELECT COUNT(*) FROM demanderessource WHERE type_ressource IS NOT NULL AND type_ressource != 'MATERIELLE';")

echo "Total demandes: $TOTAL"
echo "Avec type personnalisé: $WITH_TYPE"

if [ "$WITH_TYPE" -gt 0 ]; then
  echo "✓ Le type_ressource fonctionne correctement!"
else
  echo "✗ Tous les types sont 'MATERIELLE' - Il y a un problème"
fi
