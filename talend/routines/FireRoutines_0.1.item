package routines;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.TimeZone;

/**
 * Routines FireWatch BI : règles de nettoyage des détections NASA, utilisables dans tMap.
 */
public class FireRoutines {

    // Points d'analyse des zones N1 à N6 (mêmes valeurs que dwh.d_zone)
    private static final String[] ZONE_CODE = {"N1", "N2", "N3", "N4", "N5", "N6"};
    private static final double[] ZONE_LAT = {36.55, 36.45, 36.60, 36.85, 37.05, 36.85};
    private static final double[] ZONE_LON = {8.65, 9.45, 10.50, 8.75, 9.50, 10.75};

    /** Distance approchée en km (plan corrigé du cosinus de la latitude), suffisante à cette échelle. */
    public static double distanceKm(double lat1, double lon1, double lat2, double lon2) {
        double dLat = lat1 - lat2;
        double dLon = (lon1 - lon2) * Math.cos(Math.toRadians(lat1));
        return 111.32 * Math.sqrt(dLat * dLat + dLon * dLon);
    }

    private static int indexZoneProche(double lat, double lon) {
        int best = 0;
        double bestD = Double.MAX_VALUE;
        for (int i = 0; i < ZONE_CODE.length; i++) {
            double d = distanceKm(lat, lon, ZONE_LAT[i], ZONE_LON[i]);
            if (d < bestD) { bestD = d; best = i; }
        }
        return best;
    }

    /** Code de la zone dont le point d'analyse est le plus proche. */
    public static String zoneProche(double lat, double lon) {
        return ZONE_CODE[indexZoneProche(lat, lon)];
    }

    /** Distance (km, arrondie à 0,01) au point d'analyse de la zone la plus proche. */
    public static double distanceZoneKm(double lat, double lon) {
        int i = indexZoneProche(lat, lon);
        return Math.round(distanceKm(lat, lon, ZONE_LAT[i], ZONE_LON[i]) * 100.0) / 100.0;
    }

    /** Complète l'heure à 4 caractères : "130" devient "0130". */
    public static String pad4(String s) {
        if (s == null) return null;
        String t = s.trim();
        while (t.length() < 4) t = "0" + t;
        return t;
    }

    /** Date et heure UTC à partir de acq_date (AAAA-MM-JJ) et acq_time (HHMM) ; null si invalide. */
    public static Date horodatage(String acqDate, String acqTime) {
        try {
            if (acqDate == null || acqTime == null) return null;
            String h = pad4(acqTime);
            if (h.length() != 4) return null;
            SimpleDateFormat f = new SimpleDateFormat("yyyy-MM-ddHHmm");
            f.setLenient(false);
            f.setTimeZone(TimeZone.getTimeZone("UTC"));
            return f.parse(acqDate.trim() + h);
        } catch (Exception e) {
            return null;
        }
    }

    public static String confianceNiveau(String code) {
        if (code == null) return null;
        switch (code.trim().toLowerCase()) {
            case "l": return "faible";
            case "n": return "nominale";
            case "h": return "élevée";
            default: return null;
        }
    }

    public static String typeLibelle(Integer type) {
        if (type == null) return null;
        switch (type) {
            case 0: return "végétation présumée";
            case 1: return "volcan actif";
            case 2: return "autre source terrestre fixe";
            case 3: return "en mer ou hors terre";
            case 9: return "non renseigné (temps réel)";
            default: return null;
        }
    }

    private static Double num(String s) {
        try {
            if (s == null || s.trim().isEmpty()) return null;
            double v = Double.parseDouble(s.trim());
            return (Double.isNaN(v) || Double.isInfinite(v)) ? null : v;
        } catch (NumberFormatException e) {
            return null;
        }
    }

    /**
     * Valide une ligne brute. Renvoie null si elle est correcte, sinon la cause du rejet.
     * Le type absent (flux temps réel) n'est pas une erreur ici : il est traité à part.
     */
    public static String validerDetection(String lat, String lon, String acqDate, String acqTime,
                                          String confidence, String ti4, String frp, String dayNight, String type) {
        Double la = num(lat), lo = num(lon);
        if (la == null || lo == null) return "coordonnées illisibles";
        if (lo < 8.0 || lo > 11.0 || la < 36.0 || la > 37.5) return "hors rectangle";
        if (horodatage(acqDate, acqTime) == null) return "date ou heure invalide";
        if (confianceNiveau(confidence) == null) return "confiance inconnue";
        Double t4 = num(ti4);
        if (t4 == null || t4 <= 0) return "bright_ti4 invalide";
        Double f = num(frp);
        if (f == null || f < 0) return "frp invalide";
        String jn = dayNight == null ? "" : dayNight.trim().toUpperCase();
        if (!jn.equals("D") && !jn.equals("N")) return "jour/nuit inconnu";
        if (type != null && !type.trim().isEmpty() && !type.trim().matches("[0-3]")) return "type inconnu";
        return null;
    }

    /** Nombre décimal à partir d'un texte ; null si vide ou illisible (utile pour les colonnes facultatives). */
    public static Double dec(String s) {
        return num(s);
    }

    /** type_point : texte vide (flux temps réel) devient 9, sinon la valeur 0 à 3. */
    public static Integer typePoint(String type) {
        if (type == null || type.trim().isEmpty()) return Integer.valueOf(9);
        return Integer.valueOf(type.trim());
    }

    /** confiance_code : première lettre en minuscule (l, n ou h). */
    public static String confianceCode(String c) {
        if (c == null || c.trim().isEmpty()) return null;
        return c.trim().substring(0, 1).toLowerCase();
    }

    /** Clé naturelle d'une détection : satellite|AAAAMMJJTHHMM (UTC)|latitude|longitude (5 décimales). Même format que dwh.f_detection.detection_nk. */
    public static String cleNaturelle(String satelliteCode, Double lat, Double lon, Date observationUtc) {
        if (satelliteCode == null || lat == null || lon == null || observationUtc == null) return null;
        SimpleDateFormat f = new SimpleDateFormat("yyyyMMdd'T'HHmm");
        f.setTimeZone(TimeZone.getTimeZone("UTC"));
        return satelliteCode.trim().toUpperCase() + "|" + f.format(observationUtc) + "|"
                + String.format(java.util.Locale.ROOT, "%.5f", lat) + "|" + String.format(java.util.Locale.ROOT, "%.5f", lon);
    }

    /** date_key (AAAAMMJJ) de l'observation, en UTC. */
    public static Integer dateKey(Date observationUtc) {
        if (observationUtc == null) return null;
        SimpleDateFormat f = new SimpleDateFormat("yyyyMMdd");
        f.setTimeZone(TimeZone.getTimeZone("UTC"));
        return Integer.valueOf(f.format(observationUtc));
    }

    /** heure_key (0 à 23) de l'observation, en UTC. */
    public static Integer heureKey(Date observationUtc) {
        if (observationUtc == null) return null;
        SimpleDateFormat f = new SimpleDateFormat("H");
        f.setTimeZone(TimeZone.getTimeZone("UTC"));
        return Integer.valueOf(f.format(observationUtc));
    }

    /** Modèle météo selon le statut : era5 pour la réanalyse, ecmwf_ifs025 pour le récent et la prévision. */
    public static String modeleMeteo(String statut) {
        if (statut == null) return null;
        return statut.trim().equals("REANALYSE") ? "era5" : "ecmwf_ifs025";
    }

    /** Direction du vent : 360 degrés est la même direction que 0 degré. */
    public static Integer directionVent(Double deg) {
        if (deg == null) return null;
        int d = (int) Math.round(deg);
        return d == 360 ? 0 : d;
    }

    /**
     * Le modèle de prévision publie parfois un cumul de pluie très légèrement négatif (résidu de calcul,
     * par exemple -0,10 mm). Ce résidu vaut zéro : on le corrige à la collecte pour ne pas rejeter la journée.
     * Une valeur franchement négative est laissée telle quelle et sera rejetée par validerMeteo.
     */
    public static String precipitationPropre(String precip) {
        Double p = num(precip);
        return (p != null && p < 0 && p > -1.0) ? "0.00" : precip;
    }

    /**
     * Valide une ligne brute de météo quotidienne. Renvoie null si elle est correcte, sinon la cause du rejet.
     */
    public static String validerMeteo(String zone, String date, String tmax, String tmin, String hMoy, String hMin,
                                      String precip, String ventMax, String ventDir, String statut) {
        if (zone == null || !zone.trim().matches("N[1-6]")) return "zone inconnue";
        try {
            java.time.LocalDate.parse(date == null ? "" : date.trim());
        } catch (Exception e) {
            return "date invalide";
        }
        Double a = num(tmax), b = num(tmin), c = num(hMoy), d = num(hMin), e = num(precip), f = num(ventMax), g = num(ventDir);
        if (a == null || b == null || c == null || d == null || e == null || f == null || g == null) return "valeur manquante";
        if (!(-20 <= b && b <= a && a <= 60)) return "températures incohérentes";
        if (!(0 <= d && d <= c && c <= 100)) return "humidités incohérentes";
        if (e < 0 || f < 0) return "précipitation ou vent négatif";
        if (g < 0 || g > 360) return "direction du vent hors 0-360";
        if (statut == null || !(statut.equals("REANALYSE") || statut.equals("RECENT_MODELISE") || statut.equals("PREVISION")))
            return "statut inconnu";
        return null;
    }

    // =====================================================================================
    // Mesures calculées dans les tMap (J2, J3, J5) : elles sont écrites telles quelles dans les tables de faits
    // =====================================================================================

    /** 1 si la condition est vraie, 0 sinon, null si inconnue (mesure additive « on compte en sommant »). */
    public static Integer bit(Boolean b) { return b == null ? null : (b ? 1 : 0); }

    public static Double produit(Double a, Double b) { return (a == null || b == null) ? null : arrondi(a * b, 4); }

    public static Double difference(Double a, Double b) { return (a == null || b == null) ? null : arrondi(a - b, 2); }

    public static Double ratio(Double a, Double b) { return (a == null || b == null || b == 0) ? null : arrondi(a / b, 3); }

    public static Double arrondi(double v, int d) { double f = Math.pow(10, d); return Math.round(v * f) / f; }

    // ---------- Détections : règle R12 (point dans le contour du pays), calculée en Java dans le tMap de J2 ----------
    private static java.util.List<double[]> aretes = null;   // {x1, y1, x2, y2} de chaque côté du contour
    private static String contourCharge = null;

    /** Lit une fois le GeoJSON geoBoundaries (MultiPolygon, lon/lat) et en garde les arêtes. */
    private static synchronized void chargerContour(String dossierGeo) {
        String chemin = dossierGeo + "/geoboundaries_TUN_ADM0.geojson";
        if (chemin.equals(contourCharge)) return;
        try {
            String t = new String(java.nio.file.Files.readAllBytes(java.nio.file.Paths.get(chemin)), "UTF-8");
            int i = t.indexOf("\"coordinates\"");
            java.util.List<double[]> res = new java.util.ArrayList<double[]>();
            // Parcours des anneaux : chaque anneau est une suite [[x,y],[x,y],...] ; profondeur 3 = un point
            int prof = 0; java.util.List<double[]> anneau = null; StringBuilder nb = new StringBuilder(); double[] pt = new double[2]; int k = 0;
            for (int p = t.indexOf('[', i); p < t.length(); p++) {
                char c = t.charAt(p);
                if (c == '[') { prof++; if (prof == 3) anneau = new java.util.ArrayList<double[]>(); if (prof == 4) { k = 0; nb.setLength(0); } }
                else if (c == ']') {
                    if (prof == 4) { pt[k] = Double.parseDouble(nb.toString().trim()); anneau.add(new double[]{pt[0], pt[1]}); }
                    if (prof == 3 && anneau != null) {
                        for (int a = 0; a + 1 < anneau.size(); a++) {
                            double[] u = anneau.get(a), v = anneau.get(a + 1);
                            if (u[1] != v[1]) res.add(new double[]{u[0], u[1], v[0], v[1]});
                        }
                    }
                    prof--; if (prof == 0) break;
                }
                else if (c == ',' && prof == 4) { pt[k++] = Double.parseDouble(nb.toString().trim()); nb.setLength(0); }
                else if (prof == 4) nb.append(c);
            }
            aretes = res; contourCharge = chemin;
        } catch (Exception e) {
            throw new RuntimeException("Contour du pays illisible : " + chemin, e);
        }
    }

    /** R12 : le point est-il dans le pays ? Lancer de rayon horizontal, règle pair-impair (même règle que la version SQL de contrôle). */
    public static Boolean dansPays(Double lat, Double lon, String dossierGeo) {
        if (lat == null || lon == null) return null;
        chargerContour(dossierGeo);
        boolean dedans = false;
        for (double[] e : aretes) {
            double ymin = Math.min(e[1], e[3]), ymax = Math.max(e[1], e[3]);
            if (lat >= ymin && lat < ymax) {
                double x = (e[2] - e[0]) * (lat - e[1]) / (e[3] - e[1]) + e[0];
                if (lon < x) dedans = !dedans;
            }
        }
        return dedans;
    }

    // ---------- Détections : règle R9 (sources fixes), apprise au fil du flux ----------
    // Le flux d'archive (qui donne le type) passe avant le flux temps réel (tri du tDBInput) :
    // on apprend les sources fixes (type 2 vu au moins 10 jours distincts au même endroit) avant de reclasser les points de type 9.
    private static java.util.Map<String, java.util.Set<String>> s2Jours = new java.util.HashMap<String, java.util.Set<String>>();
    private static java.util.Map<String, double[]> s2Somme = new java.util.HashMap<String, double[]>();
    private static java.util.Set<String> s2Vus = new java.util.HashSet<String>();
    private static java.util.List<double[]> sourcesFixes = null;

    private static String cle3(double lat, double lon) {
        return java.math.BigDecimal.valueOf(lat).setScale(3, java.math.RoundingMode.HALF_UP) + "|"
             + java.math.BigDecimal.valueOf(lon).setScale(3, java.math.RoundingMode.HALF_UP);
    }

    /** Réinitialise l'apprentissage (appelé implicitement au premier passage de chaque exécution de J2). */
    public static synchronized void reinitialiserR9() {
        s2Jours.clear(); s2Somme.clear(); s2Vus.clear(); sourcesFixes = null; feuJour = null;
    }

    /** Type final de la détection : le type 9 (non renseigné) situé à moins de 1 km d'une source fixe connue devient 2. */
    public static Integer typeAvecR9(Integer typeBrut, Double lat, Double lon, String acqDate, String cleNaturelle) {
        if (typeBrut == null || lat == null || lon == null) return typeBrut;
        if (typeBrut == 2) {
            if (cleNaturelle != null && s2Vus.add(cleNaturelle)) {
                String k = cle3(lat, lon);
                s2Jours.computeIfAbsent(k, x -> new java.util.HashSet<String>()).add(acqDate.trim());
                double[] s = s2Somme.computeIfAbsent(k, x -> new double[3]);
                s[0] += lat; s[1] += lon; s[2] += 1;
                sourcesFixes = null;
            }
            return typeBrut;
        }
        if (typeBrut != 9) return typeBrut;
        if (sourcesFixes == null) {
            sourcesFixes = new java.util.ArrayList<double[]>();
            for (java.util.Map.Entry<String, java.util.Set<String>> e : s2Jours.entrySet())
                if (e.getValue().size() >= 10) { double[] s = s2Somme.get(e.getKey()); sourcesFixes.add(new double[]{s[0] / s[2], s[1] / s[2]}); }
        }
        for (double[] s : sourcesFixes) {
            if (Math.abs(lat - s[0]) < 0.02 && Math.abs(lon - s[1]) < 0.02
                && 111.32 * Math.sqrt(Math.pow(lat - s[0], 2) + Math.pow((lon - s[1]) * Math.cos(Math.toRadians(lat)), 2)) <= 1.0)
                return Integer.valueOf(2);
        }
        return typeBrut;
    }

    public static Integer nbSourcesFixes() { return sourcesFixes == null ? 0 : sourcesFixes.size(); }

    /** Détection retenue = feu de végétation (0) ou non renseigné (9) situé dans le pays. */
    public static Integer estRetenue(Integer typeFinal, Boolean dansPays) {
        if (typeFinal == null || dansPays == null) return 0;
        return ((typeFinal == 0 || typeFinal == 9) && dansPays) ? 1 : 0;
    }

    public static Double frpRetenue(Integer retenue, Double frp) { return (retenue == null || frp == null) ? null : (retenue == 1 ? frp : 0.0); }

    public static Integer estSaturee(Double ti4) { return ti4 == null ? null : (ti4 >= 367 ? 1 : 0); }

    // ---------- Météo : indicateurs de vigilance, déficit de vapeur, indice chaud-sec-venteux ----------
    public static Integer indChaleur(Double tmax) { return tmax == null ? null : (tmax >= 35 ? 1 : 0); }
    public static Integer indAirSec(Double hmin) { return hmin == null ? null : (hmin <= 30 ? 1 : 0); }
    public static Integer indVentFort(Double vent) { return vent == null ? null : (vent >= 30 ? 1 : 0); }
    public static Integer indSansPluie(Double pluie) { return pluie == null ? null : (pluie < 1 ? 1 : 0); }

    public static Integer scoreVigilance(Double tmax, Double hmin, Double vent, Double pluie) {
        if (tmax == null || hmin == null || vent == null || pluie == null) return null;
        return indChaleur(tmax) + indAirSec(hmin) + indVentFort(vent) + indSansPluie(pluie);
    }

    public static Integer risqueEleve(Integer score) { return score == null ? null : (score >= 3 ? 1 : 0); }

    /** Déficit de pression de vapeur à Tmax (hPa), formule de Magnus. */
    public static Double vpd(Double tmax, Double hmin) {
        if (tmax == null || hmin == null) return null;
        return arrondi(6.112 * Math.exp(17.67 * tmax / (tmax + 243.5)) * (1 - hmin / 100.0), 2);
    }

    /** Indice chaud-sec-venteux (Srock et al., 2018) approché en surface : vent (m/s) x déficit de vapeur (hPa). */
    public static Double indiceHdw(Double tmax, Double hmin, Double ventKmh) {
        Double v = vpd(tmax, hmin);
        return (v == null || ventKmh == null) ? null : arrondi(ventKmh / 3.6 * v, 1);
    }

    // Jours secs consécutifs : état par zone, le tDBInput de J3 trie par zone puis par date
    private static String secsZone = null; private static java.time.LocalDate secsDate = null; private static int secsN = 0;

    public static synchronized Integer joursSecs(String zone, String date, Double pluie) {
        if (zone == null || date == null || pluie == null) return null;
        java.time.LocalDate d = java.time.LocalDate.parse(date.trim());
        boolean suite = zone.equals(secsZone) && secsDate != null && d.equals(secsDate.plusDays(1));
        secsN = pluie < 1 ? (suite ? secsN + 1 : 1) : 0;
        secsZone = zone; secsDate = d;
        return secsN;
    }

    // ---------- Innovation : Indice de Danger FireWatch (IDF), calibré sur le nord de la Tunisie ----------
    // Régression logistique qui réunit trois sources de l'entrepôt : la saison propre à chaque zone, la météo du jour
    // (température maximale et humidité minimale, observées ou prévues) et l'activité récente vue par les satellites. Apprentissage 2024-2025, test 2026 :
    // AUC 0,889 contre 0,859 pour la climatologie par zone et par mois et 0,838 pour le FWI canadien calibré.
    // Coefficients produits par recherche/etude_idf.py (fichier recherche/idf_constantes_java.txt).
    //   logit(p) = B0 + ZA[zone] + ZC[zone].cos(a) + ZS[zone].sin(a) + somme(COEF[i] . x[i]),  a = 2.pi.(jour de l'année - 213) / 365,25
    private static final String[] IDF_ZONE = {"N1", "N2", "N3", "N4", "N5", "N6"};
    private static final double IDF_B0 = -1.4763128498680451;
    private static final double[] IDF_ZA = {0.0, 0.5863618165600873, 1.703286045977663, -0.0857565210899948, 1.057938271704401, 0.05041718559199091};
    private static final double[] IDF_ZC = {0.7235830699168114, 0.2883537544357604, 0.4528361676334939, 0.9787423328858857, 0.7810352606457872, 0.37177937039030245};
    private static final double[] IDF_ZS = {0.9160219080233132, 0.7368797010749283, 0.28261049418729245, 1.488134820749182, 0.9677523506318532, 0.6065971774963501};
    // Tmax (°C), humidité minimale (%), feu la veille (0/1), jours avec feu sur 7 jours (0 à 7)
    private static final double[] IDF_COEF = {0.028094669924743777, -0.0429904433317379, 0.19411453390412614, 0.25769164182193244};
    private static final double[] IDF_MOY = {24.367441860465117, 51.18741450068399, 0.22093023255813954, 1.5451436388508892};
    private static final String[] IDF_LIB = {"chaleur", "air sec", "feux récents dans la zone", "pleine saison des feux"};

    // Jours avec au moins une détection retenue, par zone : lus une seule fois dans F_DETECTION (chargée par J2 juste avant J3)
    private static java.util.Set<String> feuJour = null;

    private static String champ(java.util.Properties contexte, String nom) {
        try { Object v = contexte.getClass().getField(nom).get(contexte); return v == null ? "" : v.toString(); }
        catch (Exception e) { String v = contexte.getProperty(nom); return v == null ? "" : v; }
    }

    private static void chargerFeux(java.util.Properties contexte) {
        String sup = champ(contexte, "firewatch_pg_AdditionalParams");
        String url = "jdbc:postgresql://" + champ(contexte, "firewatch_pg_Server") + ":" + champ(contexte, "firewatch_pg_Port") + "/"
                   + champ(contexte, "firewatch_pg_Database") + (sup.isEmpty() ? "" : "?" + sup);
        java.util.Set<String> s = new java.util.HashSet<String>();
        try {
            Class.forName("org.postgresql.Driver");
            try (java.sql.Connection c = java.sql.DriverManager.getConnection(url, champ(contexte, "firewatch_pg_Login"), champ(contexte, "firewatch_pg_Password"));
                 java.sql.Statement st = c.createStatement();
                 java.sql.ResultSet r = st.executeQuery("SELECT DISTINCT z.zone_code, dd.date_jour::text FROM dwh.f_detection f "
                     + "JOIN dwh.d_zone z ON z.zone_key = f.zone_key JOIN dwh.d_date dd ON dd.date_key = f.date_key WHERE f.est_retenue = 1")) {
                while (r.next()) s.add(r.getString(1).trim() + "|" + r.getString(2));
            }
        } catch (Exception e) { throw new RuntimeException("Lecture de l'activité récente impossible : " + e.getMessage(), e); }
        feuJour = s;
    }

    /**
     * Activité récente connue pour une zone et un jour cible : {feu la veille (0/1), nombre de jours avec feu sur 7 jours}.
     * Le dernier jour utilisable est la veille du jour cible, ou hier (UTC) pour les jours à venir : une prévision
     * à J+3 repose donc sur l'activité observée jusqu'à hier, comme au moment où elle est émise.
     */
    public static synchronized int[] feuxRecents(java.util.Properties contexte, String zone, String date) {
        if (zone == null || date == null) return null;
        if (feuJour == null) chargerFeux(contexte);
        java.time.LocalDate ref = java.time.LocalDate.parse(date.trim()).minusDays(1);
        java.time.LocalDate hier = java.time.LocalDate.now(java.time.ZoneOffset.UTC).minusDays(1);
        if (ref.isAfter(hier)) ref = hier;
        int n = 0;
        for (int k = 0; k < 7; k++) if (feuJour.contains(zone.trim() + "|" + ref.minusDays(k))) n++;
        return new int[] {feuJour.contains(zone.trim() + "|" + ref) ? 1 : 0, n};
    }

    /** Contributions au logit : chaleur, air sec, feux récents (écarts à un jour moyen), saison de la zone ; dernière case = logit complet. */
    public static double[] contributionsIdf(String zone, String date, Double tmax, Double hmin, int[] feux) {
        if (zone == null || date == null || tmax == null || hmin == null || feux == null) return null;
        int z = -1;
        for (int i = 0; i < 6; i++) if (IDF_ZONE[i].equals(zone.trim())) z = i;
        if (z < 0) return null;
        double a = 2 * Math.PI * (java.time.LocalDate.parse(date.trim()).getDayOfYear() - 213) / 365.25;
        double[] x = {tmax, hmin, feux[0], feux[1]};
        double[] c = new double[5];
        c[0] = IDF_COEF[0] * (x[0] - IDF_MOY[0]);
        c[1] = IDF_COEF[1] * (x[1] - IDF_MOY[1]);
        c[2] = IDF_COEF[2] * (x[2] - IDF_MOY[2]) + IDF_COEF[3] * (x[3] - IDF_MOY[3]);
        c[3] = IDF_ZC[z] * Math.cos(a) + IDF_ZS[z] * Math.sin(a);
        double l = IDF_B0 + IDF_ZA[z] + c[3];
        for (int i = 0; i < 4; i++) l += IDF_COEF[i] * x[i];
        c[4] = l;
        return c;
    }

    /** Probabilité qu'au moins un feu soit détecté dans la zone ce jour-là (0 à 1). */
    public static Double probabiliteFeu(String zone, String date, Double tmax, Double hmin, int[] feux) {
        double[] c = contributionsIdf(zone, date, tmax, hmin, feux);
        return c == null ? null : arrondi(1 / (1 + Math.exp(-c[4])), 4);
    }

    /** Classe de danger pour l'aide à la décision. */
    public static String classeDanger(Double p) {
        if (p == null) return null;
        return p >= 0.50 ? "très élevé" : p >= 0.30 ? "élevé" : p >= 0.15 ? "modéré" : p >= 0.05 ? "faible" : "très faible";
    }

    /** Facteur qui fait le plus monter le danger ce jour-là (explication locale exacte d'un modèle linéaire) ; "aucun" en dessous de 0,10 logit. */
    public static String facteurPrincipal(String zone, String date, Double tmax, Double hmin, int[] feux) {
        double[] c = contributionsIdf(zone, date, tmax, hmin, feux);
        if (c == null) return null;
        int best = -1; double m = 0.10;
        for (int i = 0; i < 4; i++) if (c[i] > m) { m = c[i]; best = i; }
        if (best == 3) return libelleSaison(date);
        return best < 0 ? "aucun" : IDF_LIB[best];
    }

    /** Libellé du facteur saisonnier : « pleine saison des feux » est réservé à juin-octobre ; ailleurs, c'est le rythme propre à la zone. */
    public static String libelleSaison(String date) {
        int mois = java.time.LocalDate.parse(date.trim()).getMonthValue();
        return mois >= 6 && mois <= 10 ? IDF_LIB[3] : "habitude de la zone à cette période";
    }

    public static Double contributionPrincipale(String zone, String date, Double tmax, Double hmin, int[] feux) {
        double[] c = contributionsIdf(zone, date, tmax, hmin, feux);
        if (c == null) return null;
        double m = 0; for (int i = 0; i < 4; i++) m = Math.max(m, c[i]);
        return arrondi(m, 3);
    }

    // ---------- Simulation (J5) : mesures qui dépendent du pas précédent ; tDBInput trié par exécution puis par pas ----------
    private static String simExec = null; private static double simInitiale = 0, simPrecedente = 0;

    public static synchronized Double tauxCroissance(String exec, Double cumul) {
        if (exec == null || cumul == null) return null;
        Double t = null;
        if (exec.equals(simExec) && simPrecedente > 0) t = arrondi(100.0 * (cumul - simPrecedente) / simPrecedente, 1);
        if (!exec.equals(simExec)) { simExec = exec; simInitiale = cumul; }
        simPrecedente = cumul;
        return t;
    }

    /** À appeler après tauxCroissance sur la même ligne : surface / surface du jour 0. */
    public static Double facteurCroissance(String exec, Double cumul) {
        if (exec == null || cumul == null || !exec.equals(simExec) || simInitiale <= 0) return null;
        return arrondi(cumul / simInitiale, 2);
    }

    /** Indice de forme : périmètre / périmètre du disque de même surface (1 = compact, plus grand = allongé). */
    public static Double indiceForme(Double perimetreKm, Double surfaceHa) {
        if (perimetreKm == null || surfaceHa == null || surfaceHa <= 0) return null;
        return arrondi(perimetreKm / (2 * Math.sqrt(Math.PI * surfaceHa / 100.0)), 3);
    }

    /** Validation d'une ligne brute de simulation : null si correcte, sinon la cause du rejet. */
    public static String validerSimulation(String exec, String pas, String dateRef, String datePas, String zone, String lat, String lon,
                                           String surfAct, String incr, String cumul, String pmax) {
        if (exec == null || exec.trim().isEmpty()) return "exécution manquante";
        if (pas == null || !pas.trim().matches("[0-9]+")) return "pas invalide";
        try { java.time.LocalDate.parse(dateRef.trim()); java.time.LocalDate.parse(datePas.trim()); } catch (Exception e) { return "date invalide"; }
        if (zone == null || !zone.trim().matches("N[1-6]")) return "zone inconnue";
        Double la = num(lat), lo = num(lon);
        if (la == null || lo == null || la < 36 || la > 37.5 || lo < 8 || lo > 11) return "départ hors zone";
        Double a = num(surfAct), b = num(incr), c = num(cumul);
        if (a == null || b == null || c == null || a < 0 || b < 0 || c < 0) return "surface invalide";
        Double p = num(pmax);
        if (p != null && (p < 0 || p > 1)) return "probabilité hors 0-1";
        return null;
    }

    public static Integer entier(String s) { Double d = num(s); return d == null ? null : Integer.valueOf((int) Math.round(d)); }

    public static Integer dateKeyTexte(String d) { return d == null ? null : Integer.valueOf(d.trim().replace("-", "")); }
}
