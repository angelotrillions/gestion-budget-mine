-- Migration: Ajouter created_by à la table action
-- Date: 2025-11-08

ALTER TABLE action
ADD COLUMN created_by INT NULL AFTER date_action,
ADD CONSTRAINT fk_action_created_by
    FOREIGN KEY (created_by) REFERENCES utilisateur(id_ut);

-- Index pour améliorer les performances de recherche par utilisateur
CREATE INDEX idx_action_created_by ON action(created_by);
