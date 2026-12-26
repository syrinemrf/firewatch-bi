"""FireWatch BI : reconstruit l'exécutable Talend (etl/) à partir des sources versionnées dans talend/.

Talend Studio n'est pas nécessaire : le script reporte le code des composants tJava et des routines dans
  - les fichiers .item (ce que Studio ouvre : talend/process et etl/J_TEMPS_REEL/items),
  - le Java généré (etl/J_TEMPS_REEL/src),
puis recompile les classes modifiées et met à jour les jars exécutés par la chaîne.

Sources de vérité :
  talend/routines/FireRoutines.java, talend/routines/FireFlux.java     routines appelées par les tMap et les tJava
  talend/code_tjava/*.tjava                                            code des composants tJava des jobs J0

Usage : python etl/construire.py        (JDK 17 requis : javac et jar dans le PATH)
"""
import html
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

RACINE = pathlib.Path(__file__).resolve().parents[1]
TALEND = RACINE / "talend"
ETL = RACINE / "etl"
JOB = ETL / "J_TEMPS_REEL"
SRC = JOB / "src" / "main" / "java" / "local_project"
ITEMS = JOB / "items" / "local_project"
LIB = ETL / "lib"
KAFKA_JAR = "kafka-clients-3.9.0.jar"
NOUVEAU = "J0_kafka_fichiers"            # job créé à partir de J0_meteo (un seul composant tJava)
ID_NOUVEAU = "_Kf4kaFw0EfGTdawXQ-LElg"   # identifiant Talend du nouveau job (référencé par J_TEMPS_REEL)


def lire(p):
    return pathlib.Path(p).read_text(encoding="utf-8")


def ecrire(p, texte):
    pathlib.Path(p).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(p).write_text(texte, encoding="utf-8", newline="\n")


def echapper(code):
    """Texte d'un attribut XML Talend (les retours à la ligne deviennent &#xA;)."""
    return html.escape(code, quote=True).replace("&#x27;", "'").replace("\n", "&#xA;")


def injecter_item(chemin, code):
    s = lire(chemin)
    s2, n = re.subn(r'(name="CODE" value=")[^"]*(")', lambda m: m.group(1) + echapper(code) + m.group(2), s, count=1)
    assert n == 1, f"composant tJava introuvable dans {chemin}"
    ecrire(chemin, s2)


def injecter_java(chemin, code):
    s = lire(chemin)
    debut = s.index("int tos_count_tJava_1 = 0;") + len("int tos_count_tJava_1 = 0;")
    fin = s.index("/**\n * [tJava_1 begin ] stop", debut)
    ecrire(chemin, s[:debut] + "\n\t\t\n\n\n" + code.rstrip("\n") + "\n \n\n\n\n" + s[fin:])


def maj_jar(jar, dossier):
    """Remplace (ou ajoute) dans un jar les fichiers d'un dossier ; crée le jar s'il n'existe pas. Sans l'outil jar du JDK."""
    jar, dossier = pathlib.Path(jar), pathlib.Path(dossier)
    nouveaux = {p.relative_to(dossier).as_posix(): p.read_bytes() for p in dossier.rglob("*") if p.is_file()}
    anciens = {}
    if jar.exists():
        with zipfile.ZipFile(jar) as z:
            anciens = {i.filename: z.read(i.filename) for i in z.infolist() if not i.is_dir()}
    anciens.setdefault("META-INF/MANIFEST.MF", b"Manifest-Version: 1.0\r\nCreated-By: FireWatch BI\r\n\r\n")
    anciens.update(nouveaux)
    tmp = jar.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("META-INF/MANIFEST.MF", anciens.pop("META-INF/MANIFEST.MF"))
        for nom in sorted(anciens):
            z.writestr(nom, anciens[nom])
    tmp.replace(jar)


def routines():
    """Copie les routines dans les .item et reconstruit routines.jar (FireRoutines et FireFlux)."""
    for nom in ("FireRoutines", "FireFlux"):
        src = lire(TALEND / "routines" / f"{nom}.java")
        for dossier in (TALEND / "routines", ITEMS / "code" / "routines"):
            ecrire(dossier / f"{nom}_0.1.item", src)
        modele = ITEMS / "code" / "routines" / "FireRoutines_0.1.properties"
        if nom != "FireRoutines":
            p = lire(modele).replace("FireRoutines", nom)
            p = re.sub(r'_[A-Za-z0-9_-]{22}', lambda m: m.group(0)[:3] + "Fx" + m.group(0)[5:], p)
            p = p.replace("../../talend.project#" + "_-xFx", "../../talend.project#_-xar")  # l'auteur reste celui du projet
            ecrire(ITEMS / "code" / "routines" / f"{nom}_0.1.properties", p)
    with tempfile.TemporaryDirectory() as tmp:
        cp = f"{LIB / 'routines.jar'}{';' if sys.platform == 'win32' else ':'}{LIB / KAFKA_JAR}"
        subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", "--release", "11", "-cp", cp, "-d", tmp,
                        str(TALEND / "routines" / "FireRoutines.java"), str(TALEND / "routines" / "FireFlux.java")], check=True)
        maj_jar(LIB / "routines.jar", tmp)
    print("routines.jar : FireRoutines et FireFlux recompilées")


def creer_job_kafka():
    """Crée le job J0_kafka_fichiers par copie de J0_meteo (même structure : un composant tJava)."""
    paquet, classe = "j0_kafka_fichiers_0_1", NOUVEAU
    java = lire(SRC / "j0_meteo_0_1" / "J0_meteo.java").replace("j0_meteo_0_1", paquet).replace("J0_meteo", classe)
    ecrire(SRC / paquet / f"{classe}.java", java)
    for dossier in (TALEND / "process", ITEMS / "process" / "FireWatch"):
        item = lire(dossier / "J0_meteo_0.1.item")
        item = re.sub(r'internalId="_([A-Za-z0-9_-]{22})"', lambda m: f'internalId="_Kf{m.group(1)[2:]}"', item)
        item = re.sub(r'(field="TEXT" name="UNIQUE_NAME" value="tJava_1"[^>]*>)', r"\1", item)
        ecrire(dossier / f"{NOUVEAU}_0.1.item", item)
    prop = lire(ITEMS / "process" / "FireWatch" / "J0_meteo_0.1.properties")
    prop = prop.replace("_feemQOIVEfGTdawXQ-LElg", ID_NOUVEAU).replace("J0_meteo", NOUVEAU)
    prop = re.sub(r'_fe([A-Za-z0-9_-]{20})', lambda m: "_Kg" + m.group(1), prop)
    ecrire(ITEMS / "process" / "FireWatch" / f"{NOUVEAU}_0.1.properties", prop)
    capture = ITEMS / "process" / "FireWatch" / "J0_meteo_0.1.screenshot"
    if capture.exists():
        shutil.copyfile(capture, capture.with_name(f"{NOUVEAU}_0.1.screenshot"))


def brancher_temps_reel():
    """J_TEMPS_REEL : J0_nasa_nrt -> J0_meteo -> J0_kafka_fichiers -> J_PIPELINE (tRunJob_4 inséré entre 2 et 3)."""
    chemin = SRC / "j_temps_reel_0_1" / "J_TEMPS_REEL.java"
    s = lire(chemin)
    if "tRunJob_4Process" not in s:
        d = s.index("public void tRunJob_2Process(")
        f = s.index("public void tRunJob_3Process(")
        bloc = s[d:f]
        clone = (bloc.replace("tRunJob_2", "tRunJob_4").replace("j0_meteo_0_1.J0_meteo", "j0_kafka_fichiers_0_1.J0_kafka_fichiers")
                 .replace('"OnSubjobOk2"', '"OnSubjobOk3"'))
        bloc = bloc.replace("tRunJob_3Process(globalMap);", "tRunJob_4Process(globalMap);")
        s = s[:d] + bloc + clone + s[f:]
        for motif in (r"\t\t\tpublic void tRunJob_2_error\(.*?\n\t\t\t}\n", r"\t\t\tpublic void tRunJob_2_onSubJobError\(.*?\n\t\t\t}\n"):
            m = re.search(motif, s, re.S)
            assert m, motif
            s = s[:m.end()] + m.group(0).replace("tRunJob_2", "tRunJob_4") + s[m.end():]
        ecrire(chemin, s)
    for dossier in (TALEND / "process", ITEMS / "process" / "FireWatch"):
        p = dossier / "J_TEMPS_REEL_0.1.item"
        x = lire(p)
        if NOUVEAU in x:
            continue
        noeuds = re.findall(r'  <node componentName="tRunJob".*?</node>\n', x, re.S)
        assert len(noeuds) == 3
        n4 = (noeuds[1].replace('value="J0_meteo"', f'value="{NOUVEAU}"').replace("_feemQOIVEfGTdawXQ-LElg", ID_NOUVEAU)
              .replace("tRunJob_2", "tRunJob_4").replace('posX="320"', 'posX="576"'))
        n3 = noeuds[2].replace('posX="576"', 'posX="832"')
        x = x.replace(noeuds[2], n4 + n3)
        ancienne = re.search(r'  <connection connectorName="SUBJOB_OK"[^>]*source="tRunJob_2" target="tRunJob_3">.*?</connection>\n', x, re.S)
        assert ancienne
        c = ancienne.group(0)
        x = x.replace(c, c.replace('target="tRunJob_3"', 'target="tRunJob_4"')
                      + c.replace('metaname="tRunJob_2"', 'metaname="tRunJob_4"').replace('source="tRunJob_2"', 'source="tRunJob_4"'))
        sous = "  <subjob>\n    <elementParameter field=\"COLOR\" name=\"SUBJOB_COLOR\" value=\"207;226;236\"/>\n  </subjob>\n"
        x = x.replace("</talendfile:ProcessType>", sous + "</talendfile:ProcessType>")
        ecrire(p, x)


def compiler(paquet):
    """Recompile un job et remplace ses classes dans son jar (créé au besoin à partir de celui de J0_meteo)."""
    jar = JOB / f"{paquet}.jar"
    sep = ";" if sys.platform == "win32" else ":"
    cp = sep.join([str(p) for p in LIB.glob("*.jar")] + [str(p) for p in JOB.glob("*.jar")])
    with tempfile.TemporaryDirectory() as tmp:
        fichiers = [str(p) for p in (SRC / paquet).glob("*.java")]
        subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", "--release", "11", "-cp", cp, "-d", tmp] + fichiers, check=True)
        if not jar.exists():
            ctx = pathlib.Path(tmp) / "local_project" / paquet / "contexts"
            ctx.mkdir(parents=True)
            with zipfile.ZipFile(JOB / "j0_meteo_0_1.jar") as z:
                (ctx / "Default.properties").write_bytes(z.read("local_project/j0_meteo_0_1/contexts/Default.properties"))
        maj_jar(jar, tmp)
    print(f"{jar.name} : recompilé")


def indice_et_boucle():
    """Branche l'activité satellite récente dans le tMap de J3 et la boucle de vérification dans J4 (fichiers .java et .item)."""
    motif = re.compile(r"Var\.hmin, (?:Var\.vent, )?(?:Var\.secs|FireRoutines\.feuxRecents\(context, row1\.zone_code\.trim\(\), row1\.date_utc\))\)")
    nouveau = "Var.hmin, FireRoutines.feuxRecents(context, row1.zone_code.trim(), row1.date_utc))"
    for p in (SRC / "j3_f_meteo_jour_0_1" / "J3_f_meteo_jour.java", TALEND / "process" / "J3_f_meteo_jour_0.1.item",
              ITEMS / "process" / "FireWatch" / "J3_f_meteo_jour_0.1.item"):
        s, n = motif.subn(nouveau, lire(p))
        assert n == 4, (p, n)
        ecrire(p, s)
    ancien, nouveau = "SELECT ops.fn_verifier_controles();", "SELECT ops.fn_verifier_controles(); SELECT dwh.fn_boucle_verification();"
    for p in (SRC / "j4_regles_0_1" / "J4_regles.java", TALEND / "process" / "J4_regles_0.1.item",
              ITEMS / "process" / "FireWatch" / "J4_regles_0.1.item"):
        s = lire(p)
        if nouveau not in s:
            assert s.count(ancien) == 1, p
            s = s.replace(ancien, nouveau)
        ecrire(p, s)


def lanceurs():
    """Ajoute le client Kafka et le nouveau job au chemin de classes des trois lanceurs."""
    for nom, sep, prefixe in (("J_TEMPS_REEL_run.sh", ":", "$ROOT_PATH/"), ("J_TEMPS_REEL_run.bat", ";", ""), ("J_TEMPS_REEL_run.ps1", ";", "")):
        p = JOB / nom
        if not p.exists():
            continue
        s = lire(p)
        lib = (prefixe + "../lib/") if prefixe else "../lib/"
        if KAFKA_JAR not in s:
            s = s.replace(f"{lib}crypto-utils-0.31.12.jar{sep}", f"{lib}crypto-utils-0.31.12.jar{sep}{lib}{KAFKA_JAR}{sep}")
        if "j0_kafka_fichiers_0_1.jar" not in s:
            s = s.replace(f"{prefixe}j0_meteo_0_1.jar{sep}", f"{prefixe}j0_meteo_0_1.jar{sep}{prefixe}j0_kafka_fichiers_0_1.jar{sep}")
        assert KAFKA_JAR in s and "j0_kafka_fichiers_0_1.jar" in s, nom
        ecrire(p, s)


def main():
    assert (LIB / KAFKA_JAR).exists(), f"{KAFKA_JAR} absent de etl/lib"
    routines()
    creer_job_kafka()
    for job, paquet in (("J0_nasa_nrt", "j0_nasa_nrt_0_1"), ("J0_meteo", "j0_meteo_0_1"), (NOUVEAU, "j0_kafka_fichiers_0_1")):
        code = lire(TALEND / "code_tjava" / f"{job}.tjava")
        for dossier in (TALEND / "process", ITEMS / "process" / "FireWatch"):
            injecter_item(dossier / f"{job}_0.1.item", code)
        injecter_java(SRC / paquet / f"{job}.java", code)
    brancher_temps_reel()
    indice_et_boucle()
    for paquet in ("j0_nasa_nrt_0_1", "j0_meteo_0_1", "j0_kafka_fichiers_0_1", "j3_f_meteo_jour_0_1", "j4_regles_0_1", "j_temps_reel_0_1"):
        compiler(paquet)
    lanceurs()
    print("Exécutable Talend reconstruit dans etl/")


if __name__ == "__main__":
    main()
