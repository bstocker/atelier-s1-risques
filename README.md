# Atelier S1 : analyse de risque simplifiée

**Formation Cybersécurité avancée · Séance 1 · Fondamentaux, gouvernance et risques**

Vous êtes consultant(e) cybersécurité. Le **Groupement Alcyon**, un groupement de commerçants
indépendants de la grande distribution, vient de vivre un incident : un compte d'administration
d'un prestataire a servi à modifier 14 IBAN dans un fichier de virement de 2,4 M€.
La direction vous demande une **première cartographie des risques** selon la méthode **EBIOS Risk Manager**
de l'ANSSI. Ce sera le premier livrable de votre projet fil rouge.

📄 Tout le contexte est dans [`docs/organisation-alcyon.md`](docs/organisation-alcyon.md). Lisez-le d'abord (10 min).

---

## Démarrer

1. Sur la page GitHub du dépôt modèle, cliquez sur **Use this template → Create a new repository**.
   Choisissez votre compte personnel, nommez-le `atelier-s1-risques` et cochez **Private**.
   Dans *Settings → Collaborators*, ajoutez le compte GitHub du formateur.
2. Dans votre nouveau dépôt : **Code → Codespaces → Create codespace on main**. Patientez 1 à 2 minutes.
3. Dans le terminal du Codespace, tapez :

   ```bash
   make check
   ```

   Vous voyez la liste des exercices et ce qu'il reste à faire. Relancez `make check` aussi souvent que vous voulez.

> **Pas de Codespace ?** Le même dépôt fonctionne en local : VS Code + extension *Dev Containers* + Docker,
> ou simplement `pip install pyyaml` puis `make check` (ou `python outils/verifier.py`).

## Comment ça marche

- Chaque exercice est un fichier YAML dans `travail/`. Les consignes sont en commentaire en haut du fichier.
- `make check` vérifie votre travail et vous dit précisément quoi corriger.
- Les exercices sont **progressifs** : d'abord très guidés (un exemple est fourni), puis de plus en plus autonomes.
- **Bloqué ?** `make rattrapage EX=3` charge la solution des exercices 1 à 3 (votre version est sauvegardée
  dans `travail/.sauvegarde/`). Vous pouvez ainsi toujours passer à l'exercice suivant.
- Validez régulièrement votre travail :

  ```bash
  git add . && git commit -m "Exercice 2" && git push
  ```

  À chaque `push`, GitHub Actions relance la vérification (onglet **Actions** de votre dépôt).

> ⚠️ Ce dépôt ne doit contenir **aucune donnée réelle de votre entreprise** : ni mot de passe, ni nom de
> serveur, ni donnée nominative. Les cas réels se discutent à l'oral, anonymisés.

---

## Les exercices

| # | Exercice | EBIOS RM | Durée | Guidage |
|---|---|---|---|---|
| 0 | Mon profil et mes attentes | | 20 min | ●●● |
| 1 | Valeurs métier | Atelier 1 | 15 min | ●●● |
| 2 | Biens supports | Atelier 1 | 15 min | ●●○ |
| 3 | Événements redoutés et gravité | Atelier 1 | 20 min | ●●○ |
| 4 | Socle de sécurité et référentiels | Atelier 1 | 15 min | ●○○ (corrigé automatique) |
| 5 | Sources de risque et écosystème | Ateliers 2 et 3 | 20 min | ●○○ |
| 6 | Scénarios stratégiques et mesures | Atelier 3 | 25 min | ○○○ |
| + | Pour aller plus loin : identités à privilèges | | libre | ○○○ |

Les exercices 0 à 6 forment le **socle** (comptés dans la note d'ateliers). L'exercice « + » est facultatif.
Ce qui n'est pas fini en séance se termine avant la séance 2.

### Exercice 0 : mon profil et mes attentes
Fichier : `travail/00-profil.yaml`

Vous apprenez à éditer un fichier YAML, à lancer `make check` et à pousser votre travail. Vos réponses
orientent le contenu des séances suivantes. Elles ne sont pas notées.

<details><summary>💡 Indices</summary>

- YAML est sensible à l'indentation : 2 espaces, jamais de tabulation.
- `null` signifie « vide ». Remplacez-le par un entier de 0 à 5 : `{ niveau: 2, interet: 4 }`.
- Le vote doit totaliser exactement **10** points. Mettre tous ses points sur un seul thème est autorisé.
</details>

### Exercice 1 : valeurs métier
Fichier : `travail/01-valeurs-metier.yaml`

Identifiez ce que le groupement doit protéger : ses **processus** et ses **informations** essentiels.

<details><summary>💡 Indices</summary>

- Une valeur métier n'est jamais un serveur ou une application : « SAP » est un bien support, « payer les fournisseurs » est une valeur métier.
- Le responsable est un rôle métier (directeur financier, directeur supply chain...), pas la DSI.
- Pensez aux informations : données des porteurs de carte, référentiel fournisseurs...
</details>

### Exercice 2 : biens supports
Fichier : `travail/02-biens-supports.yaml`

Reliez chaque valeur métier aux éléments du SI, aux personnes et aux prestataires qui la portent.

<details><summary>💡 Indices</summary>

- Relisez la section 2 du document : chaque ligne est un bien support potentiel.
- **Les comptes sont des biens supports.** Comptes d'administration, comptes de service, comptes des prestataires : c'est par eux que l'attaquant est passé.
- Un même bien support peut porter plusieurs valeurs métier : l'AD unique les porte presque toutes.
</details>

### Exercice 3 : événements redoutés et gravité
Fichier : `travail/03-evenements-redoutes.yaml`

Pour chaque valeur métier, décrivez ce qui pourrait lui arriver de pire et estimez la gravité.

<details><summary>💡 Indices</summary>

- Formulez l'événement du point de vue métier : « les entrepôts s'arrêtent plusieurs jours », pas « le serveur WMS tombe ».
- Pour la gravité, raisonnez en ordre de grandeur : combien de magasins ? combien d'euros ? faut-il notifier la CNIL ?
- Couvrez les trois critères : Disponibilité, Intégrité, Confidentialité.
</details>

### Exercice 4 : socle de sécurité et référentiels
Fichier : `travail/04-socle.yaml`

Rattachez les 13 constats de l'audit aux fonctions du **NIST CSF 2.0** et aux thèmes de l'**ISO/IEC 27001:2022**.
`make check` corrige et explique. 11 bonnes réponses sur 13 suffisent pour valider.

<details><summary>💡 Indices</summary>

- **GV** (Gouverner) est nouveau dans la version 2.0 : politiques, rôles, et **risque fournisseurs** (GV.SC).
- La gestion des identités et des accès est dans **PR.AA** (Protéger).
- Annexe A : 5.x = mesures organisationnelles (37), 6.x = personnes (8), 7.x = physiques (14), 8.x = technologiques (34).
</details>

### Exercice 5 : sources de risque et écosystème
Fichier : `travail/05-sources-ecosysteme.yaml`

Identifiez qui pourrait attaquer Alcyon et pour quoi faire, puis évaluez la menace que représente
chaque partie prenante. `make check` calcule le niveau de menace et la zone.

<details><summary>💡 Indices</summary>

- Sources de risque classiques : cybercriminel, groupe de rançongiciel, revendeur de données, concurrent, salarié ou intervenant malveillant, activiste.
- Une partie prenante très pénétrante et peu mature est en zone de danger, même si on lui fait confiance.
- Comparez Orbis, Kappa et Caissio : mêmes métiers de prestataire, profils de menace très différents.
</details>

### Exercice 6 : scénarios stratégiques et mesures
Fichier : `travail/06-scenarios-mesures.yaml`

Racontez comment les sources de risque retenues atteignent vos événements redoutés, puis proposez
des mesures et estimez le risque résiduel. Enfin :

```bash
make carte
```

produit **`livrables/cartographie-risques.md`**, votre premier livrable fil rouge (matrices de risque
initial et résiduel, plan de traitement). Poussez-le sur GitHub.

<details><summary>💡 Indices</summary>

- Un scénario stratégique reste à haut niveau : source → partie prenante → bien support → événement redouté.
- Les mesures portent souvent sur l'écosystème : contrat, MFA, coffre PAM, bastion, revue des comptes.
- Le champ `domaine` relie chaque mesure à une séance de la formation : IAM (S2-S3), IGA (S4), PAM (S5), zero-trust (S6), cloud (S7), devsecops (S8), SOC (S9).
</details>

### ➕ Pour aller plus loin : cartographier les identités à privilèges
Fichier : `travail/99-identites-privilegiees.yaml`

Inventoriez les identités à privilèges d'Alcyon : administrateurs internes, intervenants prestataires,
comptes de service, comptes techniques, comptes bris de glace... et le futur **assistant d'IA générative**.
`make check` calcule quatre indicateurs (couverture du coffre, MFA, identités sans propriétaire, revues à jour) :
ce sont les KPI PAM et IAG des séances 4 à 7.

---

## Pour réviser

- ANSSI, *EBIOS Risk Manager, la méthode* (2024) et le *guide de la cartographie du risque numérique*
- NIST, *Cybersecurity Framework 2.0* (février 2024)
- ISO/IEC 27001:2022 et 27002:2022, annexe A
- Directive NIS2 (UE 2022/2555)
