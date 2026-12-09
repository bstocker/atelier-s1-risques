# Atelier S1 : commandes utiles (tapez `make` pour l'aide)
PY ?= python3
EX ?=

.PHONY: aide check carte rattrapage

aide:
	@echo "make check             vérifie tous les exercices"
	@echo "make check EX=3        vérifie seulement l'exercice 3"
	@echo "make carte             produit livrables/cartographie-risques.md (après l'exercice 6)"
	@echo "make rattrapage EX=3   charge la solution des exercices 1 à 3 pour continuer"

check:
	@$(PY) outils/verifier.py $(EX)

carte:
	@$(PY) outils/carte.py

rattrapage:
	@$(PY) outils/rattrapage.py $(EX)
