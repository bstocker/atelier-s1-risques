#!/usr/bin/env python3
"""Charge la solution des exercices 1 à N pour pouvoir continuer (make rattrapage EX=N).

Vos fichiers actuels sont d'abord sauvegardés dans travail/.sauvegarde/<horodatage>/.
Les exercices 1 à N sont remplacés ensemble, car les suivants réutilisent leurs identifiants.
"""
import shutil
import sys
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
TRAVAIL, SOL = RACINE / "travail", RACINE / "rattrapage"


def main() -> int:
    if len(sys.argv) < 2 or not sys.argv[1].isdigit() or not 1 <= int(sys.argv[1]) <= 6:
        print("Usage : make rattrapage EX=<1 à 6>")
        return 1
    n = int(sys.argv[1])
    sauvegarde = TRAVAIL / ".sauvegarde" / datetime.now().strftime("%Y%m%d-%H%M%S")
    sauvegarde.mkdir(parents=True)
    for k in range(1, n + 1):
        for f in SOL.glob(f"0{k}-*.yaml"):
            cible = TRAVAIL / f.name
            if cible.exists():
                shutil.copy2(cible, sauvegarde / f.name)
            shutil.copy2(f, cible)
            print(f"  ↺ {f.name} chargé (votre version : {sauvegarde.relative_to(RACINE)}/{f.name})")
    print(f"\nExercices 1 à {n} chargés. Lisez la solution, puis passez à l'exercice {n + 1}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
