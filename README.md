# Valorant Tracker

Un petit dashboard Power BI pour suivre mes performances en compétitif sur Valorant. Un script Python récupère mes derniers matchs via l'API HenrikDev, les ajoute à un fichier CSV, et Power BI s'appuie sur ce fichier pour afficher les statistiques.

<!-- Ajoutez ici une capture d'écran du dashboard, par exemple : ![Aperçu du dashboard](docs/apercu.png) -->

## Fonctionnement

1. `fetch_valorant.py` interroge l'API HenrikDev (historique des matchs et historique de RR).
2. Les nouveaux matchs sont ajoutés à `valorant_matchs.csv`. Les matchs déjà présents sont ignorés grâce à leur identifiant, il n'y a donc pas de doublons.
3. `valorant_tracker.pbix` lit le CSV et affiche le dashboard, avec le thème sombre `theme_valorant.json`.

## Données collectées

Le CSV utilise le point-virgule comme séparateur et l'encodage UTF-8 avec BOM.

| Colonne | Description |
|---|---|
| Match_ID | Identifiant unique du match |
| Date, Heure | Début du match |
| Map, Agent | Carte jouée et agent choisi |
| Resultat | Victoire ou Défaite |
| Kills, Deaths, Assists | Statistiques de base |
| KD_Ratio | Kills divisés par deaths |
| ACS | Score moyen par round |
| HS_Pourcent | Pourcentage de tirs à la tête |
| RR_Change | Variation de RR après le match |
| Rang_Actuel, ELO | Rang et ELO après le match |

## Prérequis

- Python 3.9 ou plus récent
- Power BI Desktop (pour ouvrir le fichier `.pbix`)
- Une clé API HenrikDev (gratuite, voir plus bas)

## Installation

```bash
git clone https://github.com/talchanf/valorant_tracker_dashboard.git
cd valorant_tracker
pip install -r requirements.txt
```

## Configuration

La clé API et le Riot ID ne sont **pas** dans le code. Ils sont lus depuis un fichier `.env` local, ignoré par Git.

1. Copiez le fichier d'exemple :
   ```bash
   copy .env.example .env      # Windows
   cp .env.example .env        # macOS / Linux
   ```
2. Ouvrez `.env` et renseignez vos valeurs :
   ```
   HENRIK_API_KEY=votre_cle_api_henrikdev
   VALORANT_REGION=eu
   RIOT_NAME=VotrePseudo
   RIOT_TAG=VotreTag
   ```

### Obtenir une clé API HenrikDev

La clé s'obtient via le serveur Discord de HenrikDev, dont le lien est indiqué sur leur documentation (https://docs.henrikdev.xyz). Cette clé est personnelle : ne la partagez pas et ne la publiez jamais.

## Utilisation

Mise à jour des données en ligne de commande :

```bash
python fetch_valorant.py
```

Sous Windows, deux scripts `.bat` permettent de le faire sans ouvrir de terminal. Ils fonctionnent depuis n'importe quel dossier.

| Script | Usage | Fenêtre |
|---|---|---|
| `maj_valorant.bat` | Mise à jour manuelle, à la demande | Reste ouverte pour lire le résultat |
| `auto_maj.bat` | Mise à jour automatique, lancée par le Planificateur de tâches | Silencieuse |

### Alternative 1 : mise à jour manuelle avec `maj_valorant.bat`

Double-cliquez sur `maj_valorant.bat` quand vous voulez les derniers matchs. La fenêtre affiche le nombre de nouveaux matchs ajoutés, puis attend une touche avant de se fermer.

Pour y accéder plus vite, faites un clic droit sur le fichier, puis **Envoyer vers > Bureau (créer un raccourci)**. Il suffit ensuite d'exécuter le raccourci depuis le bureau pour récupérer la dernière mise à jour. Le fichier `.lnk` du raccourci n'est pas versionné, car il contient un chemin propre à chaque machine.

### Alternative 2 : mise à jour automatique avec `auto_maj.bat`

`auto_maj.bat` est fait pour être lancé par le Planificateur de tâches Windows. Dans mon cas, une tâche l'exécute toutes les heures, sans date de fin, ce qui garde le CSV à jour sans rien faire. Il faut simplement que le PC soit allumé (ou que la tâche soit configurée pour s'exécuter dès que possible après un oubli).

Les deux alternatives peuvent coexister : le script ignore les matchs déjà présents, il n'y a donc jamais de doublons.

### Afficher les données dans Power BI

Après une mise à jour, ouvrez `valorant_tracker.pbix` dans Power BI Desktop et cliquez sur **Actualiser**.

### Si Power BI ne trouve pas le CSV

Le fichier `.pbix` peut contenir le chemin d'origine du CSV. Dans Power BI : **Accueil > Transformer les données > Paramètres de la source de données**, puis pointez vers votre copie de `valorant_matchs.csv`.

## Structure du projet

```
valorant_tracker/
├── fetch_valorant.py       # Récupération des matchs via l'API
├── valorant_matchs.csv     # Données (mises à jour par le script)
├── valorant_tracker.pbix   # Dashboard Power BI
├── theme_valorant.json     # Thème sombre du dashboard
├── maj_valorant.bat        # Lancement manuel (Windows)
├── auto_maj.bat            # Lancement silencieux (Windows)
├── .env.example            # Modèle de configuration
├── requirements.txt
└── .gitignore
```

## Limites

- Le script récupère les 10 derniers matchs compétitifs à chaque exécution. Avec une mise à jour automatique toutes les heures (voir plus haut), cela suffit largement. Si plus de 10 matchs étaient joués entre deux exécutions, les plus anciens seraient manqués.
- L'API HenrikDev est un service tiers non officiel et gratuit, soumis à des limites de requêtes. Ses réponses peuvent changer.
- Les horaires sont ceux du fuseau de la machine qui exécute le script.

## Mentions

Ce projet est un projet personnel d'apprentissage. Il n'est ni affilié ni approuvé par Riot Games. Valorant est une marque de Riot Games, Inc.
