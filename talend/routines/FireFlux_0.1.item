package routines;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;

/**
 * Routines FireWatch BI : flux d'événements Apache Kafka pour les jobs d'extraction (J0).
 *
 * Talend Open Studio for Data Integration n'a pas de composants Kafka : on utilise donc le client Java officiel
 * (kafka-clients, chargé par tLibraryLoad) depuis des composants tJava. Les jobs J0_nasa_nrt et J0_meteo
 * publient chaque détection et chaque journée météo dans un sujet ; le job J0_kafka_fichiers les consomme
 * et les fusionne dans les fichiers de la zone d'atterrissage, que J1 charge ensuite en zone de transit.
 *
 * Le courtier est donné par la variable d'environnement KAFKA_BOOTSTRAP (ex. localhost:9092).
 * Si elle est absente ou si le courtier ne répond pas, les jobs écrivent directement les fichiers (mode direct) :
 * la chaîne ne s'arrête jamais à cause de Kafka.
 */
public class FireFlux {

    public static final String SUJET_DETECTIONS = "firewatch.detections";
    public static final String SUJET_METEO = "firewatch.meteo";
    public static final String GROUPE = "firewatch-atterrissage";

    /** En-têtes des fichiers de la zone d'atterrissage (mêmes colonnes que les messages). */
    public static final String ENTETE_DETECTIONS = "latitude,longitude,bright_ti4,scan,track,acq_date,acq_time,satellite,instrument,"
            + "confidence,version,bright_ti5,frp,daynight,type,flux_nasa";
    public static final String ENTETE_METEO = "zone_code,date_utc,temperature_2m_max,temperature_2m_min,relative_humidity_2m_mean,"
            + "relative_humidity_2m_min,precipitation_sum,wind_speed_10m_max,wind_direction_10m_dominant,statut_meteo,"
            + "latitude_demandee,longitude_demandee,latitude_grille,longitude_grille,elevation_m";
    /** Colonnes de la clé naturelle : satellite, date, heure, latitude, longitude. */
    public static final int[] CLE_DETECTION = {7, 5, 6, 0, 1};
    /** Colonnes de la clé naturelle : zone, date. */
    public static final int[] CLE_METEO = {0, 1};
    /** Colonnes de tri des fichiers : date, heure, satellite pour les détections ; zone, date pour la météo. */
    public static final int[] TRI_DETECTION = {5, 6, 7, 0, 1};
    public static final int[] TRI_METEO = {0, 1};

    private static org.apache.kafka.clients.consumer.KafkaConsumer<String, String> lecteur = null;

    /** Adresse du courtier Kafka, ou null si Kafka n'est pas configuré. */
    public static String serveurs() {
        String s = System.getProperty("kafka.bootstrap");
        if (s == null || s.trim().isEmpty()) s = System.getenv("KAFKA_BOOTSTRAP");
        return (s == null || s.trim().isEmpty()) ? null : s.trim();
    }

    public static boolean actif() {
        return serveurs() != null;
    }

    private static Properties base() {
        Properties p = new Properties();
        p.put("bootstrap.servers", serveurs());
        p.put("client.id", "firewatch-talend");
        p.put("request.timeout.ms", "20000");
        p.put("default.api.timeout.ms", "30000");
        // Courtier géré dans le cloud : authentification SASL si les variables sont présentes
        String utilisateur = System.getenv("KAFKA_SASL_USER"), motDePasse = System.getenv("KAFKA_SASL_PASSWORD");
        if (utilisateur != null && !utilisateur.trim().isEmpty() && motDePasse != null) {
            String mecanisme = System.getenv("KAFKA_SASL_MECHANISM");
            if (mecanisme == null || mecanisme.trim().isEmpty()) mecanisme = "SCRAM-SHA-256";
            p.put("security.protocol", "SASL_SSL");
            p.put("sasl.mechanism", mecanisme.trim());
            String module = mecanisme.trim().startsWith("SCRAM") ? "org.apache.kafka.common.security.scram.ScramLoginModule"
                    : "org.apache.kafka.common.security.plain.PlainLoginModule";
            p.put("sasl.jaas.config", module + " required username=\"" + utilisateur.trim() + "\" password=\"" + motDePasse + "\";");
        }
        return p;
    }

    /** Crée les sujets s'ils n'existent pas (1 partition : l'ordre des messages d'une même clé est garanti). */
    public static void preparerSujets() throws Exception {
        try (org.apache.kafka.clients.admin.AdminClient admin = org.apache.kafka.clients.admin.AdminClient.create(base())) {
            java.util.Set<String> existants = admin.listTopics().names().get(30, java.util.concurrent.TimeUnit.SECONDS);
            List<org.apache.kafka.clients.admin.NewTopic> nouveaux = new ArrayList<org.apache.kafka.clients.admin.NewTopic>();
            for (String s : new String[]{SUJET_DETECTIONS, SUJET_METEO}) {
                if (!existants.contains(s)) {
                    Map<String, String> conf = new java.util.HashMap<String, String>();
                    conf.put("retention.ms", String.valueOf(7L * 24 * 3600 * 1000));   // 7 jours : moins que la fenêtre de rattrapage de 14 jours
                    conf.put("cleanup.policy", "delete");
                    nouveaux.add(new org.apache.kafka.clients.admin.NewTopic(s, 1, (short) 1).configs(conf));
                }
            }
            if (!nouveaux.isEmpty()) admin.createTopics(nouveaux).all().get(30, java.util.concurrent.TimeUnit.SECONDS);
        }
    }

    /**
     * Publie des messages {clé, valeur} dans un sujet. Producteur idempotent, accusé de réception de toutes les répliques :
     * un message n'est compté que s'il est écrit. Renvoie le nombre de messages écrits.
     */
    public static int publier(String sujet, List<String[]> messages) throws Exception {
        preparerSujets();
        Properties p = base();
        p.put("key.serializer", "org.apache.kafka.common.serialization.StringSerializer");
        p.put("value.serializer", "org.apache.kafka.common.serialization.StringSerializer");
        p.put("acks", "all");
        p.put("enable.idempotence", "true");
        p.put("delivery.timeout.ms", "60000");
        p.put("linger.ms", "20");
        List<java.util.concurrent.Future<org.apache.kafka.clients.producer.RecordMetadata>> envois =
                new ArrayList<java.util.concurrent.Future<org.apache.kafka.clients.producer.RecordMetadata>>();
        try (org.apache.kafka.clients.producer.KafkaProducer<String, String> prod =
                     new org.apache.kafka.clients.producer.KafkaProducer<String, String>(p)) {
            for (String[] m : messages)
                envois.add(prod.send(new org.apache.kafka.clients.producer.ProducerRecord<String, String>(sujet, m[0], m[1])));
            prod.flush();
            for (java.util.concurrent.Future<org.apache.kafka.clients.producer.RecordMetadata> f : envois)
                f.get(60, java.util.concurrent.TimeUnit.SECONDS);
        }
        return envois.size();
    }

    /**
     * Lit tous les messages présents dans les sujets au moment de l'appel (micro-lot), depuis le dernier décalage validé du groupe.
     * Les décalages ne sont PAS validés ici : appeler validerLecture() une fois les fichiers écrits (au moins une fois + fusion par clé
     * = aucun message perdu, aucun doublon).
     */
    public static Map<String, List<String>> consommer(String... sujets) {
        Properties p = base();
        p.put("group.id", GROUPE);
        p.put("key.deserializer", "org.apache.kafka.common.serialization.StringDeserializer");
        p.put("value.deserializer", "org.apache.kafka.common.serialization.StringDeserializer");
        p.put("enable.auto.commit", "false");
        p.put("auto.offset.reset", "earliest");
        p.put("max.poll.records", "2000");
        lecteur = new org.apache.kafka.clients.consumer.KafkaConsumer<String, String>(p);
        List<org.apache.kafka.common.TopicPartition> partitions = new ArrayList<org.apache.kafka.common.TopicPartition>();
        for (String s : sujets)
            for (org.apache.kafka.common.PartitionInfo i : lecteur.partitionsFor(s))
                partitions.add(new org.apache.kafka.common.TopicPartition(i.topic(), i.partition()));
        lecteur.assign(partitions);
        Map<org.apache.kafka.common.TopicPartition, Long> fins = lecteur.endOffsets(partitions);
        Map<String, List<String>> recus = new LinkedHashMap<String, List<String>>();
        for (String s : sujets) recus.put(s, new ArrayList<String>());
        long limite = System.currentTimeMillis() + 120000;
        while (System.currentTimeMillis() < limite) {
            boolean fini = true;
            for (org.apache.kafka.common.TopicPartition tp : partitions) if (lecteur.position(tp) < fins.get(tp)) fini = false;
            if (fini) break;
            for (org.apache.kafka.clients.consumer.ConsumerRecord<String, String> r : lecteur.poll(Duration.ofSeconds(2))) {
                if (r.offset() < fins.get(new org.apache.kafka.common.TopicPartition(r.topic(), r.partition()))) recus.get(r.topic()).add(r.value());
            }
        }
        return recus;
    }

    /** Valide les décalages lus par consommer() puis ferme le lecteur. */
    public static void validerLecture() {
        if (lecteur == null) return;
        try { lecteur.commitSync(); } finally { lecteur.close(); lecteur = null; }
    }

    /** Abandonne la lecture sans valider : les messages seront relus à la prochaine exécution. */
    public static void abandonnerLecture() {
        if (lecteur == null) return;
        try { lecteur.close(); } finally { lecteur = null; }
    }

    private static String cle(String[] v, int[] colonnes) {
        StringBuilder sb = new StringBuilder();
        for (int c : colonnes) sb.append(c < v.length ? v[c].trim() : "").append('|');
        return sb.toString();
    }

    /**
     * Fusionne des lignes CSV dans un fichier de la zone d'atterrissage, par clé naturelle :
     * une ligne déjà connue est remplacée par sa version la plus récente, rien n'est jamais effacé.
     * Écriture atomique (fichier temporaire puis remplacement). Renvoie {lignes nouvelles, lignes remplacées, total}.
     */
    public static int[] fusionner(String fichier, String entete, List<String> lignes, int[] colonnesCle, int[] colonnesTri) throws Exception {
        Path cible = java.nio.file.Paths.get(fichier);
        final int nbCol = entete.split(",", -1).length;
        Map<String, String[]> parCle = new LinkedHashMap<String, String[]>();
        if (Files.exists(cible)) {
            List<String> existant = Files.readAllLines(cible, StandardCharsets.UTF_8);
            for (int i = 1; i < existant.size(); i++) {
                String l = existant.get(i).trim();
                if (l.isEmpty()) continue;
                String[] v = l.split(",", -1);
                if (v.length < nbCol) continue;
                parCle.put(cle(v, colonnesCle), v);
            }
        }
        int nouvelles = 0, remplacees = 0;
        for (String l : lignes) {
            if (l == null || l.trim().isEmpty()) continue;
            String[] v = l.trim().split(",", -1);
            if (v.length < nbCol) continue;
            String k = cle(v, colonnesCle);
            String[] avant = parCle.put(k, v);
            if (avant == null) nouvelles++;
            else if (!String.join(",", avant).equals(String.join(",", v))) remplacees++;
        }
        List<String[]> tri = new ArrayList<String[]>(parCle.values());
        final int[] ordre = colonnesTri;
        Collections.sort(tri, new java.util.Comparator<String[]>() {
            public int compare(String[] a, String[] b) {
                for (int c : ordre) {
                    String x = a[c], y = b[c];
                    if (c == 6) { while (x.length() < 4) x = "0" + x; while (y.length() < 4) y = "0" + y; }   // acq_time : "58" avant "130"
                    int r = x.compareTo(y);
                    if (r != 0) return r;
                }
                return 0;
            }
        });
        StringBuilder sb = new StringBuilder(entete).append("\n");
        for (String[] v : tri) sb.append(String.join(",", v)).append("\n");
        Path tmp = cible.resolveSibling("_tmp_" + cible.getFileName());
        Files.write(tmp, sb.toString().getBytes(StandardCharsets.UTF_8));
        Files.move(tmp, cible, StandardCopyOption.REPLACE_EXISTING);
        return new int[]{nouvelles, remplacees, tri.size()};
    }

    /**
     * Émet un lot : dans Kafka si le courtier est configuré et répond, sinon directement dans le fichier (mode direct).
     * Renvoie une phrase de journal.
     */
    public static String emettre(String sujet, List<String[]> messages, String fichier, String entete, int[] colonnesCle, int[] colonnesTri) throws Exception {
        if (actif()) {
            try {
                int n = publier(sujet, messages);
                return n + " message(s) publié(s) dans le sujet Kafka " + sujet + " (" + serveurs() + ")";
            } catch (Exception e) {
                System.out.println("AVERTISSEMENT Kafka injoignable (" + e.getClass().getSimpleName() + ") : passage en mode direct");
            }
        }
        List<String> valeurs = new ArrayList<String>();
        for (String[] m : messages) valeurs.add(m[1]);
        int[] r = fusionner(fichier, entete, valeurs, colonnesCle, colonnesTri);
        return "mode direct (sans Kafka) : " + r[0] + " ligne(s) nouvelle(s), " + r[1] + " mise(s) à jour, " + r[2] + " dans le fichier";
    }
}
