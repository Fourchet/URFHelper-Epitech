from dotenv import load_dotenv
import os
import requests

load_dotenv()
API_KEY = os.getenv("RIOT_API_KEY")

async def global_WR(name, tag):
    headers = {"X-Riot-Token": API_KEY}

    url = f"https://europe.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{name}/{tag}"
    puuid = requests.get(url, headers=headers).json()["puuid"]

    url = f"https://euw1.api.riotgames.com/lol/league/v4/entries/by-puuid/{puuid}"
    ranked_data = requests.get(url, headers=headers).json()

    results = {}
    for mode in ranked_data:
        wins = mode["wins"]
        loses = mode["losses"]
        total = wins + loses
        if total > 0:
            wr = wins / total
        else:
            wr = 0
        results[mode["queueType"]] = {"wins": wins, "losses": loses, "wr": f"{round(wr*100,1)}%", "tier" : mode["tier"], "rank": mode["rank"]}
        print(results)
    return results