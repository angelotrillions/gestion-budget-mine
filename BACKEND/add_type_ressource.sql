-- Migration: Ajouter type_ressource à la table demanderessource
-- Date: 2025-11-08

ALTER TABLE demanderessource
ADD COLUMN type_ressource VARCHAR(32) DEFAULT 'MATERIELLE' AFTER designation;

-- Mise à jour des données existantes (optionnel)
UPDATE demanderessource SET type_ressource = 'MATERIELLE' WHERE type_ressource IS NULL;
