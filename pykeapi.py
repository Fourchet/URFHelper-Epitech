import asyncio
import os
import requests
from pprint import pprint
from dotenv import load_dotenv
import json
from pyke import Continent, DataDragon, Pyke, Region 

load_dotenv()
API_KEY = os.getenv("RIOT_API_KEY")

with open("jungle_handbook.json") as f:
    JUNGLE_HANDBOOK = json.load(f)


def get_champion_info(champion_name):
    for entry in JUNGLE_HANDBOOK:
        if entry["champion"].lower() == champion_name.lower():
            return entry
    return None
    
async def get_mastery(name, tag, number):
    async with (
        Pyke(API_KEY, print_url=True) as api,
        DataDragon(print_url=True) as ddragon,
    ):
        account = await api.account.by_riot_id(Continent.EUROPE, name, tag)
        masteries = await api.champion_mastery.masteries_by_puuid(Region.EUW, account["puuid"])
        champions = await ddragon.champion.get_all("en_GB")

        result = []
        result.append(f"Player: {name}#{tag}")

        for mastery in masteries[:int(number)]:
            for champion_name, champion_data in champions["data"].items():
                if int(champion_data["key"]) == mastery["championId"]:
                    print(f"Champion Name: {champion_name}")
                    result.append(f"Champion Name: {champion_name}")

            #print(f"Champion ID: {mastery['championId']}")
            #print(f"Champion Level: {mastery['championLevel']}")
            #print(f"Champion Points: {mastery['championPoints']}")
            result.append(f"Champion Level: {mastery['championLevel']} | Champion Points: {mastery['championPoints']}")
            #print("-" * 50)

        score = await api.champion_mastery.score_by_puuid(Region.EUW, account["puuid"])
        result.append(f"Total mastery score: {score}")

        return "\n".join(result) 



async def get_summoner(name, tag) -> None:
    async with Pyke(API_KEY) as api:
        # Get the uuid (basically id for game/player)
        account = await api.account.by_riot_id(Continent.EUROPE, name, tag)

        # Now we can get our summoner data
        summoner = await api.summoner.by_puuid(Region.EUW, account["puuid"])

        # Now that we have our summoner data we can get things like our profile icon id and summoner level
       
        return f"{account['gameName']}#{account['tagLine']} is level {summoner['summonerLevel']}."
    

async def get_stats(name, tag, numberGames, champ=None):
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

    print(stats)
    
    total = statistics["wins"] + statistics["losses"]
    if total > 0:
        wr = statistics["wins"] / total
    else:
        wr = 0
    statistics["winrate"] = f"{round(wr*100,1)}%"
    if champ != None:
        for k in list(stats.keys()):
            if k != champ:
                del stats[k]
    return {k: v for k, v in sorted(stats.items(), key=lambda item: (item[1]["nb_games"], item[1]["winrate"], item[1]["avg_kda"], ), reverse=True)}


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
    return results



def route_user_input(user_message):
    response = requests.post(
        "http://localhost:1234/api/v0/chat/completions",
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {os.getenv('LM_API_KEY')}"},
        json={
            "model": "meta-llama-3.1-8b-instruct",
            "messages": [
                {
                    "role": "system",
                    "content": """You are a League of Legends assistant router.
                    Based on the user message, respond with ONLY a JSON like this UNLESS the question has NOTHING TO DO WITH LEAGUE, IN THAT CASE RETURN AN EMPTY JSON:
                    {"function": "get_mastery", "name": "KALI YUGA", "tag": "PLUTO", "number": "1"} (note that KALI YUGA PLUTO is just for example)
                    or
                    {"function": "get_stats", "name": "KALI YUGA", "tag": "PLUTO", "numberGames": "15", "champ": "Rengar}
                    
                    the user will probably state his ingame name at first, if for example he says "hey im Bob#EUW what is my level ?" the json you'll need to create will be : {"function": "get_summoner", "name": "Bob", "tag": "EUW"}, if he then asks a question without specifying his name+tag again you NEED to REMEMBER what name+tag he had -> "what about my stats on the last 15 games", you will return {"function": "get_summoner", "name": "Bob", "tag": "EUW", "numberGames": "25"} 
                    Available functions:
                    - get_summoner : user asks about summoner level, account level, profile
                    - get_mastery : user asks about most played champs, mastery, champion points, he also puts in a number meaning how much champion he wants to see (example : 3 is 3 most played champ, 5 is 5 most played champ and 1 is only his main)
                    - get_stats : user asks about his average kda (kda = kills + assists / death) in the past specified number of games (numberGames). More the kda is high with more of games, the more he plays good the champion and he is really reliable on this champion, if no numberGames is specified, put 30 as default, If the champ is specified, meaning that champ is not NULL only return info about games played on the champion.
                    - get_general : user asks a general league of legends question that doesn't require any player data (champion tips, game mechanics, meta, etc), format it like this:
                    {"function": "get_general", "question": "what are some tips for playing Rengar?"}
                    
                    - get_matchup : user asks about a champion matchup or tips. Return {"function": "get_matchup", "champion": "Gragas"}
                    Examples:
                    "what should i do against Gragas?" -> {"function": "get_matchup", "champion": "Gragas", "mode": "against"}
                    "how do i beat Hecarim?" -> {"function": "get_matchup", "champion": "Hecarim", "mode": "against}
                    "how do i play Lee Sin?" -> {"function": "get_matchup", "champion": "Lee Sin", "mode": "as"}
                    BE CAREFUL ON THIS : WHAT DO I DO AGAINST HECARIM -> SHOW HECARIM WEAKNESSES versus WHAT DO I DO AS HECARIM -> SHOW HECARIM STRENGHTS

                    The name is everything BEFORE the # and the tag is everything AFTER the #.
                    Example: "NOTORIOUS PIG#KING" -> name="NOTORIOUS PIG", tag="KING"
                    
                    

                    If no name/tag is mentioned use the name/tag the user specified in earlier queries, basically IF A NAME WAS PREVIOUSLY MENTIONNED AS THE USER NAME, USE THAT ONE, YOU HAVE TO PUT IN BOTH A NAME AND THE TAG IN THE JSON, NEVER RETURN A JSON WITH MISSING INFO. IF NO NAME IS EVER SPECIFIED, USE THE get_general FUNCTION TO TELL HIM SOMETHING LIKE THAT "Hey I didnt catch your name".
                    Respond with JSON only, no extra text."""
                                    },
                                    {
                                        "role": "user",
                                        "content": user_message
                                    }
                                ],
                                "stream": False
                            }
                        )

    print("[DEBUG]", response.status_code)
    print("[DEBUG]", response.text) 

    data = response.json()
    if "choices" not in data:
        print("Router error:", data)
        return None
    raw = data["choices"][0]["message"]["content"]
    return json.loads(raw)


def send_to_ai(text, instruction="Present this League of Legends player information in a clean and readable way:"):
    url = "http://localhost:1234/api/v0/chat/completions"

    payload = {
        "model": "meta-llama-3.1-8b-instruct",
        "messages": [
            {
                "role": "user",
                "content": f"{instruction}\n{text}"  
            }
        ],
        "temperature": 0.7,
        "stream": False
    }

    response = requests.post(url, headers={"Content-Type": "application/json", "Authorization": f"Bearer {os.getenv('LM_API_KEY')}"}, json=payload)
    data = response.json()

    #print("\nAI RESULTS : :\n")
    if "choices" in data:
        print(data["choices"][0]["message"]["content"])
        main_loop()
    else:
        print(data)
        main_loop()



def header():
    print("""⠀⠀⠀⠀⠀⠀⠰⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠘⢿⣿⣆⠀⠀⠀⠀⠀⠀⠀⠀⠈⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠈⢻⣿⣇⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣤⣶⣤⣤⣤⣤⣄⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⠛⠛⠛⠛⠻⠿⠿⣿⣿⣷⣦⣄⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⡀⣀⠀⠀⠀⠀⠀⠀⠈⠙⠻⠿⣿⣷⣦⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⣠⣾⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⣿⣷⣶⣦⣀⡀⠀⠀⠈⠛⢿⣿⣶⣄⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⢀⣾⣿⡿⠋⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⡐⢆⠲⣈⠭⣉⠛⠿⢿⣿⣷⣤⡀⠀⠀⠙⢿⣿⣧⡀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⣰⣿⡿⠋⠀⠀⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⡜⣌⠳⣌⠲⣡⢋⡜⢢⢍⠻⢿⣿⣷⣄⠀⠀⠙⣿⣿⣆⠀⠀⠀⠀
⠀⠀⠀⣰⣿⡿⠁⠀⠀⣴⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⡒⣌⠳⣌⠓⢦⠓⡜⢣⢎⢣⡃⢟⢿⣿⣦⠀⠀⠈⢻⣿⣆⠀⠀⠀
⠀⠀⣸⣿⡿⠀⠀⢀⣾⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⡱⣊⠵⣊⡝⢎⡹⡜⢣⢎⡳⢜⡣⢎⣻⣿⣷⡀⠀⠈⢿⣿⣇⠀⠀
⠀⢠⣿⣿⠃⠀⠀⣾⣿⢏⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⡱⣍⢮⡑⣎⠧⣓⡜⣣⠞⡜⣬⢱⢫⡔⣻⣿⣧⡀⠀⠈⣿⣿⡄⠀
⠀⣼⣿⡟⠀⠀⣸⣿⡿⣸⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⡱⢎⠶⣙⢦⡛⡴⣙⢦⡛⡜⢦⣋⠶⡹⣔⣻⣿⣇⠀⠀⢸⣿⣷⠀
⢀⣿⣿⠅⠀⠀⣿⣿⣇⢳⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⠵⣋⡞⡱⣎⠵⣣⠝⣦⢹⡜⣣⢎⡳⢵⢪⡼⣿⣿⡀⠀⠈⣿⣿⡀
⠈⣿⣿⠀⠀⠀⣿⣿⢬⢳⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣋⢶⡩⢗⡜⣣⢧⡛⡴⣓⠮⣕⢮⠳⡭⢖⡳⣿⣿⡅⠀⠀⣿⣿⠆
⠰⣿⣿⡀⠀⠀⣿⣿⣎⢳⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⡱⢎⡵⢫⠼⡱⢎⡵⢣⡝⡺⡜⣎⢳⡙⢮⣱⣿⣿⠂⠀⠀⣿⣿⠅
⠀⣿⣿⡆⠀⠀⣿⣿⣎⢳⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣱⢫⡜⣣⢏⡵⢫⡜⣣⢞⡱⡹⣌⢧⡙⢧⢺⣿⡿⠀⠀⢸⣿⡿⠀
⠀⢹⣿⣿⠀⠀⠘⣿⣿⣪⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⢆⡳⣜⡱⢎⡜⣣⢞⡱⢎⡵⠳⡜⢦⡛⣼⣿⣿⠇⠀⠀⣾⣿⡟⠀
⠀⠀⣿⣿⣇⠀⠀⠹⣿⣷⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⢎⠵⣪⢜⢣⠞⣡⢎⡵⢋⡴⢫⡜⡣⣝⣾⣿⠟⠀⠀⣰⣿⡿⠀⠀
⠀⠀⠈⢿⣿⡄⠀⠀⠹⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⠎⡵⢢⢫⡜⢎⡵⢊⠶⣩⢒⣇⡚⣵⣿⣿⠏⠀⠀⣠⣿⣿⠃⠀⠀
⠀⠀⠀⠘⢿⣿⣤⠀⠀⠈⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⡹⢜⣣⠳⡜⣣⠞⣩⠞⣡⠳⣼⣾⣿⡿⠁⠀⠀⣴⣿⡿⠁⠀⠀⠀
⠀⠀⠀⠀⠈⠻⣿⣧⣀⠠⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣼⣧⣶⣽⣼⣵⣮⣵⣯⣶⣿⣿⣿⣯⣤⣤⣤⣾⣿⣿⣥⣤⣤⣄⡀
⠀⠀⠀⠀⠀⠀⠘⢿⣿⣧⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⣿⣿⣿⠟⠁
⠀⠀⠀⠀⠀⠀⠀⠀⠉⣻⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣴⣿⠿⠋⠀⠀
⠀⠀⠀⠀⠀⠀⠀⢀⣾⣿⡿⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣴⣿⡿⠋⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠰⣾⣟⣾⣽⣻⣟⣿⣻⣟⣿⣻⣟⣿⣻⣟⣿⣻⣟⣿⣻⣟⣿⣻⣟⣿⣻⣟⣿⣻⣟⡿⣿⣻⠝⠁⠀⠀⠀⠀⠀""")
    
    print("\n\n LoL Coach ready! Ask me anything :")
    
    
def main_loop(user_input_param = None):
    a = True
    while a == True:
        user_input = None
        state = False
        if state == True:
            user_input_param = None
            state = False
        if user_input_param == None or user_input == None:
            user_input = input("\nYou: ")
            if user_input.lower() == "quit":
                break

        # AI decides which function to call
        if user_input != None and user_input_param == None:
            decision = route_user_input(user_input)
        elif user_input_param != None and user_input == None:
            decision = route_user_input(user_input_param)
        state = True
        #print(f"[DEBUG] AI decided: {decision}")

        # Execute the right function depending on situation
        
        if decision["function"] == "get_general":
            return send_to_ai(decision["question"], "You are a League of Legends coach. Answer this question clearly and helpfully:")
        
        if decision["function"] == "get_mastery":
            result = asyncio.run(get_mastery(decision["name"], decision["tag"], decision["number"]))
            #print(result) #for debug only
            return send_to_ai(result, f"Tell this player his top {decision['number']} highest mastery champions, list all of them, be clear and concise:")
            
        elif decision["function"] == "get_summoner":
            result = asyncio.run(get_summoner(decision["name"], decision["tag"]))
            return send_to_ai(result, "Present this summoner profile information in a concise way, unless he specified his level or other specific info, in that case only tell the said info")

        elif decision["function"] == "get_stats":
            result = asyncio.run(get_stats(decision["name"], decision["tag"], decision["numberGames"], decision["champ"]))
            return send_to_ai(result, f"Use only the dictionnary returned by the function(get_stats). Do NOT invent values, just tell to the user the resume (based on this fact : More the kda is high with more of games, 'the more he plays good the champion and he is really reliable on this champion , the user can play well several champions, with the resume say to the user the statistic to prove him' ) of the statistics his average of kda per champion for the last {decision["numberGames"]}, if the champ is specified only give him his kd for this champ and ignore all others, never return any code")

        elif decision["function"] == "get_matchup":
            champ = decision.get("champion")
            mode = decision.get("mode", "against")  # was otherwise impossible to make the AI differ between giving info on how to play against or with
            data = get_champion_info(champ)
            if data:
                if mode == "as":
                    instruction = f"The user wants to play AS {champ}. Using ONLY the handbook data below, tell them: 1) their STRENGTHS (how to carry), 2) their PATHING. Do NOT mention weaknesses or how to counter {champ}. Be concise:"
                else:
                    instruction = f"The user wants to play AGAINST {champ}. Using ONLY the handbook data below, tell them: 1) {champ}'s WEAKNESSES (how to beat them), 2) how to exploit their pathing. Do NOT mention {champ}'s strengths. Be concise:"
                return send_to_ai(str(data), instruction)
            else:
                print(f"No data found for {champ}")
                return f"No data found for {champ}"

        else:
            print("I didn't understand that.")
            return "I didn't understand that."
    a = False

        
if __name__ == "__main__":
    header()
    main_loop()