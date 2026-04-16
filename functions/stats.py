import os
import requests
from dotenv import load_dotenv
from pprint import pprint

load_dotenv()
API_KEY = os.getenv("RIOT_API_KEY")

<<<<<<< HEAD
async def get_stats(name, tag, numberGames=35, champ_input=None):
=======
async def get_stats(name, tag, numberGames=35, champ=None):
>>>>>>> df8c18ca7cb3b1a58b156f61431ccf107283b4b0
    headers = {"X-Riot-Token": API_KEY}

    url = f"https://europe.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{name}/{tag}"
    puuid = requests.get(url, headers=headers).json().get("puuid")
    url = f"https://europe.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?count={numberGames}"
    matchs = requests.get(url, headers=headers).json()
    stats = {}
    for match_id in matchs:
        url = f"https://europe.api.riotgames.com/lol/match/v5/matches/{match_id}"
        data = requests.get(url, headers=headers).json()
        if data.get("info", {}).get("queueId") in [420, 440]:
            for name in data.get("info").get("participants"):
                if name.get('puuid') == puuid:
                    #pprint(name)
                    champ = name.get("championName")
                    kills = name.get("kills")
                    deaths = name.get("deaths")
                    assists = name.get("assists")
                    win = name.get("win")
                    if deaths == 0:
                        kda = (kills + assists) 
                    else :
                        kda = (kills + assists) / deaths

                    if champ not in stats.keys():
                        stats[champ] = {"avg_kda": kda, "nb_games": 1, "wins": 1 if win else 0, "losses": 0 if win else 1}
                    else:
                        stats[champ]["avg_kda"] += kda
                        stats[champ]["nb_games"] += 1
                        stats[champ]["wins"] += 1 if win else 0
                        stats[champ]["losses"] += 0 if win else 1

    for statistics in stats.values():
        statistics["avg_kda"] = statistics["avg_kda"] / statistics["nb_games"]
<<<<<<< HEAD
        total = statistics["wins"] + statistics["losses"]
        if total > 0:
            wr = statistics["wins"] / total
        else:
            wr = 0
        statistics["winrate"] = f"{round(wr*100,1)}%"
    if champ_input != None:
=======

    #print(stats)
    
    total = statistics["wins"] + statistics["losses"]
    if total > 0:
        wr = statistics["wins"] / total
    else:
        wr = 0
    statistics["winrate"] = f"{round(wr*100,1)}%"
    if champ != None:
>>>>>>> df8c18ca7cb3b1a58b156f61431ccf107283b4b0
        for k in list(stats.keys()):
            if k != champ_input:
                del stats[k]
    return {k: v for k, v in sorted(stats.items(), key=lambda item: (item[1]["nb_games"], item[1]["winrate"], item[1]["avg_kda"], ), reverse=True)}