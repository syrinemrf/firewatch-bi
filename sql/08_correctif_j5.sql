-- FireWatch BI - 08 : correctif J5 (statut EN_COURS autorisé pendant le chargement Talend de la simulation)
ALTER TABLE ops.sim_execution DROP CONSTRAINT IF EXISTS sim_execution_statut_check;
ALTER TABLE ops.sim_execution ADD CONSTRAINT sim_execution_statut_check CHECK (statut IN ('EN_COURS', 'CHARGEE', 'ECHEC'));
