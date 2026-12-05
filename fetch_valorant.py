import csv
import os
import sys
from datetime import datetime
import requests


def load_env(path=".env"):
    """Charge les variables du fichier .env (sans dépendance externe)."""
    full_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), path)
    if not os.path.exists(full_path):
        return
    with open(full_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env()

# --- CONFIGURATION (lue depuis le fichier .env, jamais écrite en dur) ---
API_KEY = os.environ.get("HENRIK_API_KEY", "")
REGION = os.environ.get("VALORANT_REGION", "eu")
RIOT_NAME = os.environ.get("RIOT_NAME", "")
RIOT_TAG = os.environ.get("RIOT_TAG", "")
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "valorant_matchs.csv")
# -------------------------------------------------------------------------

if not API_KEY or not RIOT_NAME or not RIOT_TAG:
    sys.exit(
        "Configuration incomplète : copiez .env.example en .env puis renseignez "
        "HENRIK_API_KEY, RIOT_NAME et RIOT_TAG."
    )

HEADERS = [
    "Match_ID", "Date", "Heure", "Map", "Agent", "Resultat",
    "Kills", "Deaths", "Assists", "KD_Ratio", "ACS", "HS_Pourcent",
    "RR_Change", "Rang_Actuel", "ELO"
]

def get_existing_match_ids(filename):
    if not os.path.exists(filename):
        return set()
    with open(filename, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        return {row["Match_ID"] for row in reader if "Match_ID" in row}

def fetch_data():
    req_headers = {"Authorization": API_KEY} if API_KEY else {}
    
    # Construction sécurisée de l'URL de base
    base_url = "https://" + "api.henrikdev.xyz" + "/valorant"
    
    mmr_url = f"{base_url}/v1/mmr-history/{REGION}/{RIOT_NAME}/{RIOT_TAG}"
    print("Appel URL MMR :", mmr_url)
    mmr_res = requests.get(mmr_url, headers=req_headers, timeout=30).json()
    
    mmr_map = {}
    if "data" in mmr_res:
        for item in mmr_res["data"]:
            mmr_map[item["match_id"]] = {
                "rr_change": item["mmr_change_to_last_game"],
                "rank": item["currenttierpatched"],
                "elo": item["elo"]
            }

    matches_url = f"{base_url}/v3/matches/{REGION}/{RIOT_NAME}/{RIOT_TAG}?mode=competitive&size=10"
    print("Appel URL Matchs :", matches_url)
    matches_res = requests.get(matches_url, headers=req_headers, timeout=30).json()

    if "data" not in matches_res:
        print("Erreur lors de la récupération des matchs :", matches_res)
        return

    existing_ids = get_existing_match_ids(CSV_FILE)
    new_rows = []

    for match in reversed(matches_res["data"]):
        match_id = match["metadata"]["matchid"]
        if match_id in existing_ids:
            continue

        player = next(
            (p for p in match["players"]["all_players"]
             if p["name"].lower() == RIOT_NAME.lower() and p["tag"].lower() == RIOT_TAG.lower()),
            None
        )

        if not player:
            continue

        team_color = player["team"].lower()
        resultat = "Victoire" if match["teams"][team_color]["has_won"] else "Défaite"
        
        kills = player["stats"]["kills"]
        deaths = player["stats"]["deaths"]
        assists = player["stats"]["assists"]
        kd_ratio = round(kills / deaths, 2) if deaths > 0 else kills
        
        rounds = match["metadata"]["rounds_played"]
        acs = round(player["stats"]["score"] / rounds) if rounds > 0 else 0
        
        hs = player["stats"]["headshots"]
        total_shots = hs + player["stats"]["bodyshots"] + player["stats"]["legshots"]
        hs_percent = round((hs / total_shots) * 100, 1) if total_shots > 0 else 0

        dt = datetime.fromtimestamp(match["metadata"]["game_start"])
        date_str = dt.strftime("%Y-%m-%d")
        heure_str = dt.strftime("%H:%M")

        mmr_info = mmr_map.get(match_id, {"rr_change": 0, "rank": "N/A", "elo": ""})

        new_rows.append([
            match_id, date_str, heure_str, match["metadata"]["map"],
            player["character"], resultat, kills, deaths, assists,
            kd_ratio, acs, hs_percent, mmr_info["rr_change"],
            mmr_info["rank"], mmr_info["elo"]
        ])

    file_exists = os.path.exists(CSV_FILE)
    if new_rows:
        with open(CSV_FILE, mode="a", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            if not file_exists:
                writer.writerow(HEADERS)
            writer.writerows(new_rows)
        print(f"✅ {len(new_rows)} nouveau(x) match(s) ajouté(s) à {CSV_FILE} !")
    else:
        print("ℹ️ Aucun nouveau match à ajouter.")

if __name__ == "__main__":
    fetch_data()
