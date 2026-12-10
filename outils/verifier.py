#!/usr/bin/env python3
"""Vérification automatique de l'atelier S1 (analyse de risque simplifiée).

Usage :
    python outils/verifier.py            # vérifie tous les exercices
    python outils/verifier.py 3          # vérifie seulement l'exercice 3
    python outils/verifier.py --ci       # mode CI : code retour 1 si un exercice du socle échoue
"""
from __future__ import annotations

import re
import sys
from datetime import date, datetime
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
TRAVAIL = RACINE / "travail"

VERT, ROUGE, JAUNE, GRIS, GRAS, FIN = "\033[32m", "\033[31m", "\033[33m", "\033[90m", "\033[1m", "\033[0m"

THEMES = [
    "S1_gouvernance_risques", "S2_iam_cycle_de_vie", "S3_authentification_sso",
    "S4_iga_habilitations", "S5_pam_bastion", "S6_ad_zero_trust", "S7_cloud_api_secrets",
    "S8_devsecops", "S9_soc_reponse_incident", "S10_architecture",
]
PARTIES_PRENANTES = {
    "PP-ORBIS": "prestataire", "PP-KAPPA": "prestataire", "PP-CAISSIO": "prestataire",
    "PP-LOGIVIA": "partenaire", "PP-BANQUE": "partenaire",
    "PP-ADHERENTS": "client interne", "PP-CLOUD": "fournisseur",
}
TYPES_BS = {"serveur", "application", "reseau", "identite", "personne", "prestataire", "site", "donnee"}
IMPACTS = {"financier", "juridique", "image", "operationnel", "humain"}
CSF = {"GV", "ID", "PR", "DE", "RS", "RC"}
ISO = {"organisationnel", "personnes", "physique", "technologique"}
DOMAINES = {"gouvernance", "IAM", "IGA", "PAM", "zero-trust", "cloud", "devsecops", "SOC",
            "sensibilisation", "continuite"}
TYPES_ID = {"humain-interne", "humain-prestataire", "service", "technique", "agent-ia", "bris-de-glace"}

# Corrigé de l'exercice 4 : réponses acceptées et explication.
CORRIGE_SOCLE = {
    "C01": ({"GV"}, {"organisationnel"}, "Une politique relève de la gouvernance (GV.PO) ; ISO 5.1 / 5.19."),
    "C02": ({"ID"}, {"organisationnel"}, "Connaître ses actifs = Identifier (ID.AM) ; ISO 5.9 inventaire."),
    "C03": ({"PR"}, {"technologique"}, "Authentification = Protéger (PR.AA) ; ISO 8.5 authentification sécurisée."),
    "C04": ({"PR"}, {"technologique"}, "Accès à privilèges = Protéger (PR.AA) ; ISO 8.2 droits d'accès à privilèges."),
    "C05": ({"DE"}, {"technologique"}, "Surveillance continue = Détecter (DE.CM) ; ISO 8.15 / 8.16 journalisation."),
    "C06": ({"PR"}, {"organisationnel"}, "Cycle de vie des identités = Protéger (PR.AA) ; ISO 5.16 / 5.18."),
    "C07": ({"PR", "GV"}, {"organisationnel", "technologique"},
            "Revue des droits = Protéger (PR.AA-05), pilotée par la gouvernance ; ISO 5.18 (ou 8.2)."),
    "C08": ({"RS"}, {"organisationnel"}, "Plan de réponse = Répondre (RS.MA) ; ISO 5.24 / 5.26."),
    "C09": ({"RC"}, {"organisationnel"}, "Plan de reprise = Rétablir (RC.RP) ; ISO 5.30 continuité TIC."),
    "C10": ({"PR"}, {"personnes"}, "Sensibilisation = Protéger (PR.AT) ; ISO 6.3."),
    "C11": ({"GV"}, {"organisationnel"}, "Risque fournisseurs = Gouverner (GV.SC) ; ISO 5.20 sécurité dans les accords."),
    "C12": ({"ID"}, {"technologique"}, "Vulnérabilités = Identifier (ID.RA-01) ; ISO 8.8."),
    "C13": ({"PR"}, {"physique"}, "Accès physique = Protéger (PR.AA-06) ; ISO 7.2 contrôle d'accès physique."),
}


class Resultat:
    def __init__(self) -> None:
        self.erreurs: list[str] = []
        self.infos: list[str] = []

    def err(self, msg: str) -> None:
        self.erreurs.append(msg)

    def info(self, msg: str) -> None:
        self.infos.append(msg)

    @property
    def ok(self) -> bool:
        return not self.erreurs


def charger(nom: str, r: Resultat) -> dict | None:
    chemin = TRAVAIL / nom
    if not chemin.exists():
        r.err(f"Fichier introuvable : travail/{nom}")
        return None
    try:
        data = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        ligne = getattr(getattr(e, "problem_mark", None), "line", None)
        ou = f" (vers la ligne {ligne + 1})" if ligne is not None else ""
        r.err(f"travail/{nom} n'est pas un YAML valide{ou}. Vérifiez l'indentation (2 espaces) et les « : ».")
        return None
    return data or {}


def liste(data: dict | None, cle: str) -> list:
    if not data:
        return []
    val = data.get(cle)
    return val if isinstance(val, list) else []


def vide(v) -> bool:
    return v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, (list, dict)) and not v)


# --------------------------------------------------------------------------- exercices

def ex0() -> Resultat:
    r = Resultat()
    d = charger("00-profil.yaml", r)
    if d is None:
        return r
    for champ in ("nom", "poste"):
        if vide(d.get(champ)):
            r.err(f"Renseignez le champ « {champ} ».")
    themes = d.get("themes") or {}
    incomplets = [t for t in THEMES
                  if not all(isinstance((themes.get(t) or {}).get(k), int)
                             and 0 <= (themes.get(t) or {}).get(k) <= 5 for k in ("niveau", "interet"))]
    if incomplets:
        r.err(f"{len(incomplets)} thème(s) sans niveau ou intérêt valide (entier de 0 à 5), "
              f"par exemple {incomplets[0]}.")
    vote = d.get("vote") or {}
    total = 0
    for t in THEMES:
        x = vote.get(t, 0)
        if not isinstance(x, int) or x < 0:
            r.err(f"vote.{t} : les points de priorité sont des entiers positifs ou nuls.")
        else:
            total += x
    if total != 10:
        r.err(f"vote : répartissez exactement 10 points de priorité entre les thèmes (total actuel : {total}).")
    q = d.get("questions") or {}
    remplies = sum(1 for v in q.values() if not vide(v))
    if remplies < 2:
        r.err("Répondez au moins à 2 questions libres (section « questions »).")
    if r.ok:
        r.info("Pensez à valider et pousser : git add . && git commit -m \"Exercice 0\" && git push")
    return r


def _vm() -> dict:
    d = yaml.safe_load((TRAVAIL / "01-valeurs-metier.yaml").read_text(encoding="utf-8")) or {}
    return {v.get("id"): v for v in liste(d, "valeurs_metier") if isinstance(v, dict)}


def ex1() -> Resultat:
    r = Resultat()
    d = charger("01-valeurs-metier.yaml", r)
    if d is None:
        return r
    vms = liste(d, "valeurs_metier")
    if len(vms) < 4:
        r.err(f"Au moins 4 valeurs métier attendues (actuellement : {len(vms)}). Relisez la section 4 du document.")
    ids = set()
    for v in vms:
        i = v.get("id") if isinstance(v, dict) else None
        if not i or not re.fullmatch(r"VM-\d{2}", str(i)):
            r.err(f"Identifiant invalide : {i!r} (format attendu VM-01).")
            continue
        if i in ids:
            r.err(f"Identifiant en double : {i}.")
        ids.add(i)
        if v.get("nature") not in {"processus", "information"}:
            r.err(f"{i} : nature doit valoir « processus » ou « information ».")
        for champ in ("nom", "responsable"):
            if vide(v.get(champ)):
                r.err(f"{i} : renseignez « {champ} ».")
        resp = str(v.get("responsable") or "").lower()
        if any(m in resp for m in ("dsi", "informatique", "alcyon systèmes", "rssi")):
            r.err(f"{i} : le responsable d'une valeur métier est un rôle MÉTIER, pas la DSI ni le RSSI.")
        nom = str(v.get("nom") or "").lower()
        if any(m in nom for m in ("serveur", "sap", "active directory", "vpn", "wms")):
            r.err(f"{i} : « {v.get('nom')} » ressemble à un bien support (exercice 2), pas à une valeur métier.")
    if vms and not any(isinstance(v, dict) and v.get("nature") == "information" for v in vms):
        r.err("Ajoutez au moins une valeur métier de nature « information » (ex. données des porteurs de carte).")
    return r


def ex2() -> Resultat:
    r = Resultat()
    d = charger("02-biens-supports.yaml", r)
    if d is None:
        return r
    vms = _vm()
    bss = liste(d, "biens_supports")
    if len(bss) < 8:
        r.err(f"Au moins 8 biens supports attendus (actuellement : {len(bss)}).")
    couverts = set()
    nb_identite = 0
    for b in bss:
        if not isinstance(b, dict):
            continue
        i = b.get("id")
        if not i or not re.fullmatch(r"BS-\d{2}", str(i)):
            r.err(f"Identifiant invalide : {i!r} (format attendu BS-01).")
            continue
        if b.get("type") not in TYPES_BS:
            r.err(f"{i} : type « {b.get('type')} » inconnu. Choix : {', '.join(sorted(TYPES_BS))}.")
        if b.get("type") == "identite":
            nb_identite += 1
        liens = b.get("valeurs_metier") or []
        if not liens:
            r.err(f"{i} : reliez-le à au moins une valeur métier.")
        for vm in liens:
            if vm not in vms:
                r.err(f"{i} : la valeur métier {vm} n'existe pas dans l'exercice 1.")
            couverts.add(vm)
    for vm in vms:
        if vm not in couverts:
            r.err(f"La valeur métier {vm} ne repose sur aucun bien support.")
    if nb_identite < 2:
        r.err(f"Au moins 2 biens supports de type « identite » attendus (actuellement : {nb_identite}). "
              "Indice : relisez la ligne VPN-PRESTA et l'incident.")
    if not any(isinstance(b, dict) and b.get("type") == "prestataire" for b in bss):
        r.info("Astuce : un prestataire peut aussi être un bien support (ex. les intervenants Orbis).")
    return r


def _er() -> dict:
    d = yaml.safe_load((TRAVAIL / "03-evenements-redoutes.yaml").read_text(encoding="utf-8")) or {}
    return {e.get("id"): e for e in liste(d, "evenements_redoutes") if isinstance(e, dict)}


def ex3() -> Resultat:
    r = Resultat()
    d = charger("03-evenements-redoutes.yaml", r)
    if d is None:
        return r
    vms = _vm()
    ers = liste(d, "evenements_redoutes")
    if not ers:
        r.err("Aucun événement redouté. Décommentez l'exemple et complétez-le.")
        return r
    couverts, criteres = set(), set()
    for e in ers:
        if not isinstance(e, dict):
            continue
        i = e.get("id")
        if not i or not re.fullmatch(r"ER-\d{2}", str(i)):
            r.err(f"Identifiant invalide : {i!r} (format attendu ER-01).")
            continue
        if e.get("valeur_metier") not in vms:
            r.err(f"{i} : valeur métier {e.get('valeur_metier')!r} inconnue.")
        couverts.add(e.get("valeur_metier"))
        if e.get("critere") not in {"D", "I", "C"}:
            r.err(f"{i} : critere doit valoir D, I ou C.")
        criteres.add(e.get("critere"))
        imp = e.get("impacts") or []
        if not imp or any(x not in IMPACTS for x in imp):
            r.err(f"{i} : impacts à choisir parmi {', '.join(sorted(IMPACTS))}.")
        g = e.get("gravite")
        if not isinstance(g, int) or not 1 <= g <= 4:
            r.err(f"{i} : gravite doit être un entier de 1 à 4.")
        if vide(e.get("justification")):
            r.err(f"{i} : justifiez la gravité (montant, nombre de magasins, obligation de notification...).")
        if vide(e.get("description")):
            r.err(f"{i} : décrivez l'événement redouté.")
    for vm in vms:
        if vm not in couverts:
            r.err(f"La valeur métier {vm} n'a aucun événement redouté.")
    if not any(isinstance(e, dict) and isinstance(e.get("gravite"), int) and e["gravite"] >= 3 for e in ers):
        r.err("Aucun événement de gravité 3 ou 4 : l'incident de 2,4 M€ n'était pourtant qu'un « presque ».")
    if len(criteres & {"D", "I", "C"}) < 3:
        r.info("Astuce : couvrez les trois critères D, I et C (ex. fuite des données fidélité = C).")
    return r


def ex4() -> Resultat:
    r = Resultat()
    d = charger("04-socle.yaml", r)
    if d is None:
        return r
    rep = d.get("constats") or {}
    bons = 0
    for c, (csf_ok, iso_ok, explication) in CORRIGE_SOCLE.items():
        v = rep.get(c) or {}
        csf, iso = str(v.get("csf") or "").strip().upper(), normaliser_iso(v.get("iso"))
        if not csf or not iso:
            r.err(f"{c} : réponse incomplète.")
            continue
        if csf not in CSF:
            r.err(f"{c} : « {csf} » n'est pas une fonction du NIST CSF 2.0 (GV, ID, PR, DE, RS, RC).")
            continue
        if iso not in ISO:
            r.err(f"{c} : « {iso} » n'est pas un thème ISO 27001 (organisationnel, personnes, physique, technologique, ou 5.x à 8.x).")
            continue
        if csf in csf_ok and iso in iso_ok:
            bons += 1
        else:
            quoi = []
            if csf not in csf_ok:
                quoi.append("fonction CSF")
            if iso not in iso_ok:
                quoi.append("thème ISO")
            r.err(f"{c} : {' et '.join(quoi)} à revoir.")
    r.info(f"Score : {bons}/13.")
    if r.ok or bons >= 10:
        r.infos.append("Explications :")
        r.infos.extend(f"  {c} : {e}" for c, (_, _, e) in CORRIGE_SOCLE.items())
        if bons >= 11:
            r.erreurs.clear()  # 11/13 suffit pour valider : la classification comporte une part d'interprétation
    return r


def normaliser_iso(valeur) -> str:
    """Accepte le nom du thème ou son numéro de chapitre : « organisationnel », « 5 », « 5.x », « 5.9 », « A.5.9 »."""
    texte = str(valeur if valeur is not None else "").strip().lower()
    texte = texte.removeprefix("a.").removeprefix("a ")
    chapitres = {"5": "organisationnel", "6": "personnes", "7": "physique", "8": "technologique"}
    m = re.match(r"^([5-8])(\.|$)", texte)
    if m:
        return chapitres[m.group(1)]
    synonymes = {"organisationnelle": "organisationnel", "organisationnelles": "organisationnel",
                 "organisationnels": "organisationnel", "personne": "personnes",
                 "physiques": "physique", "technologiques": "technologique"}
    return synonymes.get(texte, texte)


def menace(p: dict) -> float | None:
    try:
        return (p["dependance"] * p["penetration"]) / (p["maturite"] * p["confiance"])
    except (KeyError, TypeError, ZeroDivisionError):
        return None


def zone(m: float) -> str:
    return "danger" if m >= 2.5 else "contrôle" if m >= 1 else "veille"


def ex5() -> Resultat:
    r = Resultat()
    d = charger("05-sources-ecosysteme.yaml", r)
    if d is None:
        return r
    srovs = liste(d, "sources_de_risque")
    if len(srovs) < 3:
        r.err(f"Au moins 3 couples SR/OV attendus (actuellement : {len(srovs)}).")
    retenus = 0
    for s in srovs:
        if not isinstance(s, dict):
            continue
        i = s.get("id")
        if not i or not re.fullmatch(r"SROV-\d{2}", str(i)):
            r.err(f"Identifiant invalide : {i!r} (format attendu SROV-01).")
            continue
        for k in ("source", "objectif"):
            if vide(s.get(k)):
                r.err(f"{i} : renseignez « {k} ».")
        notes = [s.get(k) for k in ("motivation", "ressources", "activite")]
        if not all(isinstance(n, int) and 1 <= n <= 3 for n in notes):
            r.err(f"{i} : motivation, ressources et activite sont des entiers de 1 à 3.")
            continue
        score = sum(notes)
        if s.get("retenu") is True:
            retenus += 1
            if score < 6:
                r.info(f"{i} : retenu avec un score de {score}/9, justifiez ce choix à l'oral.")
        elif s.get("retenu") is not False:
            r.err(f"{i} : retenu doit valoir true ou false.")
    if retenus < 2:
        r.err(f"Au moins 2 couples retenus attendus (actuellement : {retenus}).")
    pps = d.get("parties_prenantes") or {}
    tableau = []
    for pp in PARTIES_PRENANTES:
        p = pps.get(pp) or {}
        if not all(isinstance(p.get(k), int) and 1 <= p.get(k) <= 4
                   for k in ("dependance", "penetration", "maturite", "confiance")):
            r.err(f"{pp} : les 4 critères sont des entiers de 1 à 4.")
            continue
        m = menace(p)
        tableau.append((pp, m))
    if tableau:
        r.info("Niveau de menace calculé :")
        for pp, m in sorted(tableau, key=lambda x: -x[1]):
            r.info(f"  {pp:<13} {m:5.2f}  → {zone(m)}")
    orbis = dict(tableau).get("PP-ORBIS")
    if orbis is not None and orbis < 2.5:
        r.err("PP-ORBIS n'est pas en zone de danger. Relisez ses faits : comptes d'admin de domaine "
              "hors coffre, VPN sans MFA, aucune certification... et l'incident !")
    return r


def ex6() -> Resultat:
    r = Resultat()
    d = charger("06-scenarios-mesures.yaml", r)
    if d is None:
        return r
    ers = _er()
    d5 = yaml.safe_load((TRAVAIL / "05-sources-ecosysteme.yaml").read_text(encoding="utf-8")) or {}
    srovs = {s.get("id"): s for s in liste(d5, "sources_de_risque") if isinstance(s, dict)}
    d2 = yaml.safe_load((TRAVAIL / "02-biens-supports.yaml").read_text(encoding="utf-8")) or {}
    bss = {b.get("id") for b in liste(d2, "biens_supports") if isinstance(b, dict)}
    scs = liste(d, "scenarios")
    if len(scs) < 2:
        r.err(f"Au moins 2 scénarios stratégiques attendus (actuellement : {len(scs)}).")
    ids, via_presta, sources_couvertes, baisse = set(), False, set(), False
    for s in scs:
        if not isinstance(s, dict):
            continue
        i = s.get("id")
        if not i or not re.fullmatch(r"SS-\d{2}", str(i)):
            r.err(f"Identifiant invalide : {i!r} (format attendu SS-01).")
            continue
        ids.add(i)
        if s.get("source") not in srovs:
            r.err(f"{i} : source {s.get('source')!r} inconnue (exercice 5).")
        sources_couvertes.add(s.get("source"))
        for pp in s.get("parties_prenantes") or []:
            if pp not in PARTIES_PRENANTES:
                r.err(f"{i} : partie prenante {pp!r} inconnue.")
            elif PARTIES_PRENANTES[pp] == "prestataire":
                via_presta = True
        er = ers.get(s.get("evenement_redoute"))
        if er is None:
            r.err(f"{i} : événement redouté {s.get('evenement_redoute')!r} inconnu (exercice 3).")
        elif s.get("gravite") != er.get("gravite"):
            r.err(f"{i} : la gravité doit reprendre celle de {er.get('id')} ({er.get('gravite')}).")
        if vide(s.get("chemin")):
            r.err(f"{i} : décrivez le chemin d'attaque.")
        v = s.get("vraisemblance")
        if not isinstance(v, int) or not 1 <= v <= 4:
            r.err(f"{i} : vraisemblance doit être un entier de 1 à 4.")
            continue
        res = s.get("residuel") or {}
        rg, rv = res.get("gravite"), res.get("vraisemblance")
        if not (isinstance(rg, int) and isinstance(rv, int)):
            r.err(f"{i} : renseignez le risque résiduel (gravite et vraisemblance).")
            continue
        if isinstance(s.get("gravite"), int) and (rg > s["gravite"] or rv > v):
            r.err(f"{i} : le risque résiduel ne peut pas dépasser le risque initial.")
        if isinstance(s.get("gravite"), int) and (rg < s["gravite"] or rv < v):
            baisse = True
    if scs and not via_presta:
        r.err("Aucun scénario ne passe par un prestataire : c'est pourtant le cas de l'incident de départ.")
    for sid, s in srovs.items():
        if s.get("retenu") is True and sid not in sources_couvertes:
            r.err(f"Le couple retenu {sid} n'est couvert par aucun scénario.")
    if scs and not baisse:
        r.err("Vos mesures ne réduisent aucun risque : baissez la vraisemblance ou la gravité résiduelle d'au moins un scénario.")
    mesures = [m for m in liste(d, "mesures") if isinstance(m, dict)]
    par_sc: dict[str, list] = {}
    for m in mesures:
        i = m.get("id", "?")
        par_sc.setdefault(m.get("scenario"), []).append(m)
        if m.get("scenario") not in ids:
            r.err(f"{i} : scénario {m.get('scenario')!r} inconnu.")
        if vide(m.get("mesure")):
            r.err(f"{i} : décrivez la mesure.")
        if m.get("cible") not in PARTIES_PRENANTES and m.get("cible") not in bss:
            r.err(f"{i} : cible {m.get('cible')!r} inconnue (PP-... ou BS-... de l'exercice 2).")
        if m.get("csf") not in CSF:
            r.err(f"{i} : csf doit valoir GV, ID, PR, DE, RS ou RC.")
        if m.get("domaine") not in DOMAINES:
            r.err(f"{i} : domaine à choisir parmi {', '.join(sorted(DOMAINES))}.")
    for sid in ids:
        if len(par_sc.get(sid, [])) < 2:
            r.err(f"{sid} : au moins 2 mesures attendues.")
    fonctions = {m.get("csf") for m in mesures}
    if mesures and not fonctions & {"DE", "RS"}:
        r.info("Astuce : ajoutez une mesure de détection ou de réponse. Le SOC n'a rien vu de l'incident...")
    if r.ok:
        r.info("Lancez maintenant `make carte` pour produire votre livrable fil rouge.")
    return r


def bonus() -> Resultat:
    r = Resultat()
    d = charger("99-identites-privilegiees.yaml", r)
    if d is None:
        return r
    ids = [i for i in liste(d, "identites") if isinstance(i, dict)]
    if len(ids) < 8:
        r.err(f"Au moins 8 identités attendues (actuellement : {len(ids)}).")
    types = {i.get("type") for i in ids}
    for i in ids:
        if i.get("type") not in TYPES_ID:
            r.err(f"{i.get('id')} : type à choisir parmi {', '.join(sorted(TYPES_ID))}.")
        dr = i.get("derniere_revue")
        if dr is not None and not isinstance(dr, (date, datetime)):
            r.err(f"{i.get('id')} : derniere_revue au format AAAA-MM-JJ ou null.")
    for t in ("agent-ia", "bris-de-glace"):
        if t not in types:
            r.err(f"Ajoutez au moins une identité de type « {t} ».")
    if ids:
        n = len(ids)
        coffre = sum(1 for i in ids if i.get("dans_coffre") is True) / n
        humains = [i for i in ids if str(i.get("type", "")).startswith("humain")]
        mfa = sum(1 for i in humains if i.get("mfa") is True) / len(humains) if humains else 0
        orphelins = sum(1 for i in ids if vide(i.get("proprietaire"))) / n
        aujourd_hui = date.today()
        revus = sum(1 for i in ids if isinstance(i.get("derniere_revue"), date)
                    and (aujourd_hui - i["derniere_revue"]).days <= 365) / n
        r.info("Indicateurs (KPI PAM / IAG) :")
        r.info(f"  Couverture du coffre ........ {coffre:6.0%}")
        r.info(f"  MFA sur les comptes humains . {mfa:6.0%}")
        r.info(f"  Identités sans propriétaire . {orphelins:6.0%}")
        r.info(f"  Revues de moins de 12 mois .. {revus:6.0%}")
    return r


EXERCICES = [
    ("0", "Mon profil et mes attentes", ex0, True),
    ("1", "Valeurs métier", ex1, True),
    ("2", "Biens supports", ex2, True),
    ("3", "Événements redoutés", ex3, True),
    ("4", "Socle de sécurité et référentiels", ex4, True),
    ("5", "Sources de risque et écosystème", ex5, True),
    ("6", "Scénarios stratégiques et mesures", ex6, True),
    ("+", "Pour aller plus loin : identités à privilèges", bonus, False),
]


def main(argv: list[str]) -> int:
    ci = "--ci" in argv
    choix = [a for a in argv if not a.startswith("--")]
    print(f"\n{GRAS}Atelier S1 : analyse de risque simplifiée du Groupement Alcyon{FIN}\n")
    reussis, echec_socle, premier_bloque = 0, False, None
    for num, titre, fn, socle in EXERCICES:
        if choix and num not in choix:
            continue
        try:
            res = fn()
        except FileNotFoundError as e:
            res = Resultat()
            res.err(f"Fichier manquant : {Path(e.filename).name}")
        except Exception as e:  # garde-fou : un YAML inattendu ne doit pas planter la vérification
            res = Resultat()
            res.err(f"Contenu inattendu ({type(e).__name__}: {e}). Vérifiez la structure du fichier.")
        if res.ok:
            reussis += 1 if socle else 0
            print(f" {VERT}✔{FIN} Exercice {num} : {titre}")
        else:
            if socle:
                echec_socle = True
                if num != "0":  # le profil ne bloque pas l'analyse de risque
                    premier_bloque = premier_bloque or num
            couleur = ROUGE if socle else JAUNE
            print(f" {couleur}✘{FIN} Exercice {num} : {titre}")
            if not choix and premier_bloque not in (None, num) and socle and num != "0":
                print(f"   {GRIS}(terminez d'abord l'exercice {premier_bloque}){FIN}")
                continue
            for e in res.erreurs[:6]:
                print(f"   {couleur}→{FIN} {e}")
            if len(res.erreurs) > 6:
                print(f"   {GRIS}... et {len(res.erreurs) - 6} autre(s) point(s){FIN}")
        for i in res.infos:
            print(f"   {GRIS}{i}{FIN}")
    if not choix:
        total = sum(1 for e in EXERCICES if e[3])
        barre = "█" * reussis + "░" * (total - reussis)
        print(f"\n Progression : {barre} {reussis}/{total}")
        if premier_bloque is not None:
            print(f" Bloqué ? {GRIS}make rattrapage EX={premier_bloque}{FIN} charge une solution pour continuer.\n")
        elif echec_socle:
            print(f" Il ne reste que votre profil (exercice 0) à compléter.\n")
        else:
            print(f" {VERT}Socle terminé, bravo !{FIN} Il reste le « Pour aller plus loin ».\n")
    return 1 if (ci and echec_socle) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
