import asyncio
import os
import requests

from dotenv import load_dotenv

from pyke import Continent, DataDragon, Pyke, Region 

load_dotenv()
API_KEY = os.getenv("RIOT_API_KEY")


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
        # First we are going to need our puuid
        account = await api.account.by_riot_id(Continent.EUROPE, name, tag)

        # Now we can get our summoner data
        summoner = await api.summoner.by_puuid(Region.EUW, account["puuid"])

        # Now that we have our summoner data we can get things like our profile icon id and summoner level
        # Which we cannot get with the account endpoint alone
        return f"{account['gameName']}#{account['tagLine']} is level {summoner['summonerLevel']}."




        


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
                    Based on the user message, respond with ONLY a JSON like this:
                    {"function": "get_mastery", "name": "KALI YUGA", "tag": "PLUTO", "number": "1"}

                    Available functions:
                    - get_summoner : user asks about summoner level, account level, profile
                    - get_mastery : user asks about most played champs, mastery, champion points, he also puts in a number meaning how much champion he wants to see (example : 3 is 3 most played champ, 5 is 5 most played champ and 1 is only his main)

                    The name is everything BEFORE the # and the tag is everything AFTER the #.
                    Example: "NOTORIOUS PIG#KING" -> name="NOTORIOUS PIG", tag="KING"

                    If no name/tag is mentioned use the defaults: name="KALI YUGA", tag="PLUTO", YOU HAVE TO PUT IN THE DEFAULTS IF THE NAME ISNT SPECIFIED IN THE PROMPT, NEVER RETURN A JSON WITH MISSING INFO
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

    #print("[DEBUG]", response.status_code)
    #print("[DEBUG]", response.text) 
    import json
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
    else:
        print(data)



def main_loop():
    print("LoL Coach ready! Ask me anything.")
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() == "quit":
            break

        # AI decides which function to call
        decision = route_user_input(user_input)
        #print(f"[DEBUG] AI decided: {decision}")

        # Execute the right function depending on situation
        if decision["function"] == "get_mastery":
            result = asyncio.run(get_mastery(decision["name"], decision["tag"], decision["number"]))
            #print(result) #for debug only
            send_to_ai(result, f"Tell this player his top {decision['number']} highest mastery champions, list all of them, be clear and concise:")
            
        elif decision["function"] == "get_summoner":
            result = asyncio.run(get_summoner(decision["name"], decision["tag"]))
            send_to_ai(result, "Present this summoner profile information in a concise way, unless he specified his level or other specific info, in that case only tell the said info")

        else:
            print("I didn't understand that.")
            continue


        
if __name__ == "__main__":
    main_loop()