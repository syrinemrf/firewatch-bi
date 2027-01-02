-- FireWatch BI : corrections avant publication (rejouable)
-- 1. « pleine saison des feux » réservé à juin-octobre, comme dans FireRoutines.libelleSaison
UPDATE dwh.f_meteo_jour f SET facteur_principal = 'habitude de la zone'
FROM dwh.d_date d WHERE d.date_key = f.date_key AND d.mois NOT BETWEEN 6 AND 10 AND f.facteur_principal IN ('pleine saison des feux', 'habitude de la zone à cette période');
UPDATE dwh.f_prevision_idf f SET facteur_principal = 'habitude de la zone'
FROM dwh.d_date d WHERE d.date_key = f.date_cible_key AND d.mois NOT BETWEEN 6 AND 10 AND f.facteur_principal IN ('pleine saison des feux', 'habitude de la zone à cette période');

-- 2. Fiabilité : prévisions reconstituées a posteriori et prévisions émises en direct séparées.
--    J+0 est exclu : sa météo vient de calculs du jour même, donc en partie postérieurs au début de la journée prévue.
CREATE OR REPLACE VIEW dwh.v_fiabilite_origine AS
WITH r AS (
    SELECT origine, annee, echeance_j, date_cible, feu_observe, probabilite_corrigee, erreur_quadratique, erreur_quadratique_climatologie,
           rank() OVER w + (count(*) OVER (PARTITION BY origine, annee, echeance_j, probabilite_corrigee) - 1) / 2.0 AS rang
    FROM dwh.v_verification_prevision
    WHERE echeance_j BETWEEN 1 AND 7
    WINDOW w AS (PARTITION BY origine, annee, echeance_j ORDER BY probabilite_corrigee)
)
SELECT origine, annee, echeance_j, count(*) AS nb_previsions, sum(feu_observe) AS nb_jours_feu,
       min(date_cible) AS premier_jour, max(date_cible) AS dernier_jour,
       round(avg(probabilite_corrigee), 4) AS probabilite_annoncee, round(avg(feu_observe), 4) AS frequence_observee,
       round(avg(probabilite_corrigee) - avg(feu_observe), 4) AS biais,
       round(avg(erreur_quadratique), 6) AS brier, round(avg(erreur_quadratique_climatologie), 6) AS brier_climatologie,
       round(((sum(rang) FILTER (WHERE feu_observe = 1) - sum(feu_observe) * (sum(feu_observe) + 1) / 2.0)
              / NULLIF(sum(feu_observe) * (count(*) - sum(feu_observe)), 0))::numeric, 4) AS auc
FROM r GROUP BY origine, annee, echeance_j;

CREATE OR REPLACE VIEW dwh.v_fiabilite_classe_origine AS
SELECT origine, annee, echeance_j, dwh.fn_classe_danger(probabilite_corrigee) AS classe_danger, count(*) AS nb_previsions,
       round(avg(probabilite_corrigee), 4) AS probabilite_annoncee, round(avg(feu_observe), 4) AS frequence_observee,
       sum(feu_observe) AS nb_jours_feu
FROM dwh.v_verification_prevision
WHERE echeance_j BETWEEN 1 AND 7
GROUP BY origine, annee, echeance_j, dwh.fn_classe_danger(probabilite_corrigee);
