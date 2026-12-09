#!/usr/bin/env python3
"""Produit livrables/cartographie-risques.md à partir des exercices 1 à 6 (livrable fil rouge)."""
from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
T = RACINE / "travail"
SORTIE = RACINE / "livrables" / "cartographie-risques.md"


def lire(nom: str) -> dict:
    return yaml.safe_load((T / nom).read_text(encoding="utf-8")) or {}


def liste(d: dict, cle: str) -> list:
    v = d.get(cle)
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def couleur(g: int, v: int) -> str:
    s = g * v
    return "🟥" if s >= 9 else "🟧" if s >= 6 else "🟨" if s >= 3 else "🟩"


def matrice(scs: list, cle: str | None) -> list[str]:
    lignes = ["| Gravité ↓ / Vraisemblance → | V1 | V2 | V3 | V4 |", "|---|---|---|---|---|"]
    for g in (4, 3, 2, 1):
        cells = []
        for v in (1, 2, 3, 4):
            ici = []
            for s in scs:
                src = s.get(cle) or {} if cle else s
                if src.get("gravite") == g and src.get("vraisemblance") == v:
                    ici.append(s["id"])
            cells.append(f"{couleur(g, v)} {' '.join(ici)}".strip())
        lignes.append(f"| **G{g}** | " + " | ".join(cells) + " |")
    return lignes


def main() -> None:
    profil = lire("00-profil.yaml")
    vms = liste(lire("01-valeurs-metier.yaml"), "valeurs_metier")
    bss = liste(lire("02-biens-supports.yaml"), "biens_supports")
    ers = liste(lire("03-evenements-redoutes.yaml"), "evenements_redoutes")
    d5 = lire("05-sources-ecosysteme.yaml")
    d6 = lire("06-scenarios-mesures.yaml")
    scs, mes = liste(d6, "scenarios"), liste(d6, "mesures")
    out = [
        "# Cartographie des risques du Groupement Alcyon",
        "",
        f"*Livrable fil rouge n° 1 · {profil.get('nom') or 'auditeur'} · généré le {date.today():%d/%m/%Y}*",
        "",
        "## 1. Valeurs métier et biens supports",
        "",
        "| Valeur métier | Nature | Responsable | Biens supports |",
        "|---|---|---|---|",
    ]
    for vm in vms:
        sup = ", ".join(b.get("nom", b.get("id")) for b in bss if vm.get("id") in (b.get("valeurs_metier") or []))
        out.append(f"| {vm.get('id')} {vm.get('nom')} | {vm.get('nature')} | {vm.get('responsable')} | {sup} |")
    out += ["", "## 2. Événements redoutés", "", "| ID | Valeur métier | Critère | Description | Gravité |", "|---|---|---|---|---|"]
    for e in sorted(ers, key=lambda e: -(e.get("gravite") or 0)):
        out.append(f"| {e.get('id')} | {e.get('valeur_metier')} | {e.get('critere')} | {e.get('description')} | G{e.get('gravite')} |")
    out += ["", "## 3. Sources de risque retenues", ""]
    for s in liste(d5, "sources_de_risque"):
        if s.get("retenu"):
            out.append(f"- **{s.get('id')}** : {s.get('source')}, pour *{s.get('objectif')}*")
    pps = d5.get("parties_prenantes") or {}
    out += ["", "## 4. Menace de l'écosystème", "", "| Partie prenante | Menace | Zone |", "|---|---|---|"]
    vals = []
    for pp, p in pps.items():
        try:
            m = p["dependance"] * p["penetration"] / (p["maturite"] * p["confiance"])
            vals.append((pp, m))
        except (TypeError, KeyError, ZeroDivisionError):
            continue
    for pp, m in sorted(vals, key=lambda x: -x[1]):
        z = "🟥 danger" if m >= 2.5 else "🟧 contrôle" if m >= 1 else "🟩 veille"
        out.append(f"| {pp} | {m:.2f} | {z} |")
    out += ["", "## 5. Scénarios stratégiques", ""]
    for s in scs:
        out.append(f"**{s.get('id')}** ({s.get('source')} → {', '.join(s.get('parties_prenantes') or [])} → {s.get('evenement_redoute')}) : "
                   f"{str(s.get('chemin') or '').strip()}")
        out.append("")
    out += ["### Risque initial", ""] + matrice(scs, None)
    out += ["", "### Risque résiduel (après mesures)", ""] + matrice(scs, "residuel")
    out += ["", "## 6. Plan de traitement", "", "| Mesure | Scénario | Cible | NIST CSF | Domaine |", "|---|---|---|---|---|"]
    for m in mes:
        out.append(f"| {m.get('id')} {m.get('mesure')} | {m.get('scenario')} | {m.get('cible')} | {m.get('csf')} | {m.get('domaine')} |")
    out += ["", "---", "*Les domaines IAM, IGA, PAM, zero-trust, cloud, devsecops et SOC renvoient aux séances 2 à 9 de la formation.*", ""]
    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text("\n".join(out), encoding="utf-8")
    print(f"✔ Livrable écrit : {SORTIE.relative_to(RACINE)}  (ouvrez-le avec Ctrl+Maj+V pour l'aperçu)")


if __name__ == "__main__":
    main()
