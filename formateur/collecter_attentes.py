#!/usr/bin/env python3
"""OUTIL FORMATEUR : agrège les fichiers travail/00-profil.yaml des dépôts des auditeurs.

Prérequis : gh (GitHub CLI) connecté, accès en lecture aux dépôts des auditeurs.
Usage :
    python formateur/collecter_attentes.py depots.txt > synthese-attentes.md
depots.txt contient un dépôt par ligne, au format proprietaire/nom (ex. wbella/atelier-s1-risques).
Sans accès GitHub, placez les fichiers YAML dans un dossier et passez ce dossier à la place.
"""
import base64
import json
import subprocess
import sys
from pathlib import Path

import yaml

THEMES = ["S1_gouvernance_risques", "S2_iam_cycle_de_vie", "S3_authentification_sso",
          "S4_iga_habilitations", "S5_pam_bastion", "S6_ad_zero_trust", "S7_cloud_api_secrets",
          "S8_devsecops", "S9_soc_reponse_incident", "S10_architecture"]


def profils(source: str):
    p = Path(source)
    if p.is_dir():
        for f in sorted(p.glob("*.yaml")):
            yield f.stem, yaml.safe_load(f.read_text(encoding="utf-8"))
        return
    for depot in filter(None, (l.strip() for l in p.read_text().splitlines())):
        try:
            brut = subprocess.run(["gh", "api", f"repos/{depot}/contents/travail/00-profil.yaml"],
                                  capture_output=True, text=True, check=True).stdout
            contenu = base64.b64decode(json.loads(brut)["content"]).decode("utf-8")
            yield depot, yaml.safe_load(contenu)
        except Exception as e:  # dépôt privé, fichier absent...
            print(f"<!-- {depot} ignoré : {e} -->")


def moyenne(xs):
    xs = [x for x in xs if isinstance(x, int)]
    return sum(xs) / len(xs) if xs else float("nan")


def main():
    data = [(d, p) for d, p in profils(sys.argv[1]) if p]
    n = len(data)
    print(f"# Synthèse des attentes ({n} réponses)\n")
    print("| Thème | Niveau moyen (0-3) | Intérêt moyen (0-3) | Points de vote | Niveau min / max |")
    print("|---|---|---|---|---|")
    lignes = []
    for t in THEMES:
        niv = [((p.get("themes") or {}).get(t) or {}).get("niveau") for _, p in data]
        it = [((p.get("themes") or {}).get(t) or {}).get("interet") for _, p in data]
        vote = sum(((p.get("vote") or {}).get(t) or 0) for _, p in data)
        nv = [x for x in niv if isinstance(x, int)]
        lignes.append((vote, t, moyenne(niv), moyenne(it), f"{min(nv) if nv else '-'} / {max(nv) if nv else '-'}"))
    for vote, t, nm, im, mm in sorted(lignes, reverse=True):
        print(f"| {t} | {nm:.1f} | {im:.1f} | **{vote}** | {mm} |")
    print("\n## Participants\n")
    for d, p in data:
        print(f"- **{p.get('nom')}** ({p.get('poste')}) : outils {', '.join(p.get('outils_quotidien') or []) or 'non précisés'}")
    print("\n## Réponses libres\n")
    for q in ("irritant_acces", "processus_habilitation", "kpi_suivis", "pam_bastion", "cas_a_traiter"):
        print(f"### {q}\n")
        for _, p in data:
            r = ((p.get("questions") or {}).get(q) or "").strip()
            if r:
                print(f"- {p.get('nom')} : {r}")
        print()


if __name__ == "__main__":
    main()
