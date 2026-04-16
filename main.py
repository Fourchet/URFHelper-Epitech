import asyncio
import os
import requests
import json

#function imports

from functions.champion_info import get_champion_info
from functions.global_stats import global_WR
from functions.mastery import get_mastery
from functions.stats import get_stats
from functions.summoner import get_summoner

from functions.TBI.header import header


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
                    Based on the user message, respond with ONLY a JSON like this UNLESS the question has NOTHING TO DO WITH LEAGUE OF LEGENDS (although if the question contains videogames terms, assume its about league of legends), IN THAT CASE RETURN AN EMPTY JSON:
                    {"function": "get_mastery", "name": "KALI YUGA", "tag": "PLUTO", "number": "1"} (use this is the user mentions "points", "most played champ" etc.)
                    or
                    {"function": "get_stats", "name": "KALI YUGA", "tag": "PLUTO", "numberGames": "15", "champ": "Rengar} (use this if the user mentions "stats", "kda" etc.)
                    
                    
                    Available functions:
                    - get_summoner : user asks about summoner level, account level, profile
                    - get_mastery : user asks about most played champs, mastery, champion points, he also puts in a number meaning how much champion he wants to see (example : 3 is 3 most played champ, 5 is 5 most played champ and 1 is only his main)
                    - get_stats : user asks about his average kda (kda = kills + assists / death) in the past specified number of games (numberGames). More the kda is high with more of games, the more he plays good the champion and he is really reliable on this champion, if no numberGames is specified, put 30 as default, If the champ is specified, meaning that champ is not NULL only return info about games played on the champion.
                    - get_general : user asks a general league of legends question that doesn't require any player data (champion tips, game mechanics, meta, etc), format it like this:
                    {"function": "get_general", "question": "what are some tips for playing Rengar?"}
                    - global_WR : user asks about his rank and winrate, format it like this : {"function": "global_WR", "name" : "example1", "tag": "tag1"} (use this function when the user says something like "whats my rank" or "what's my winrate")
                    
                    - get_matchup : user asks about a champion matchup or tips. Return {"function": "get_matchup", "champion": "Gragas"}
                    Examples:
                    "what should i do against Gragas?" -> {"function": "get_matchup", "champion": "Gragas", "mode": "against"}
                    "how do i beat Hecarim?" -> {"function": "get_matchup", "champion": "Hecarim", "mode": "against}
                    "how do i play Lee Sin?" -> {"function": "get_matchup", "champion": "Lee Sin", "mode": "as"}
                    BE CAREFUL ON THIS : WHAT DO I DO AGAINST HECARIM -> SHOW HECARIM WEAKNESSES versus WHAT DO I DO AS HECARIM -> SHOW HECARIM STRENGHTS

                    The name is everything BEFORE the # and the tag is everything AFTER the #.
                    Example: "NOTORIOUS PIG#KING" -> name="NOTORIOUS PIG", tag="KING"
                    
                    

                    YOU HAVE TO PUT BOTH A NAME AND A TAG IN THE JSON, NEVER RETURN A JSON WITH MISSING INFO.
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
        return data["choices"][0]["message"]["content"]
    else:
        print(data)
        return data


defaultname = ""
defaulttag = ""
    
async def input_loop():
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() == "quit":
            break
        await main_loop(user_input)

async def main_loop(user_input = None):

    # AI decides which function to call
    try:
        if user_input != None:
            decision = route_user_input(user_input)
<<<<<<< HEAD:pykeapi.py
        elif user_input_param != None and user_input == None:
            decision = route_user_input(user_input_param)
        state = True
        #print(f"[DEBUG] AI decided: {decision}")

        # Execute the right function depending on situation
        global defaultname, defaulttag

        print("THATS MY NAME ==="+defaulttag, defaultname)
        if decision.get("name") and decision.get("tag"):
            defaultname = decision["name"]
            defaulttag = decision["tag"]
            print("THATS MY NEW NAME ==="+defaulttag, defaultname)

        
        if decision["function"] == "get_general":
            return send_to_ai(decision["question"], "You are a League of Legends coach. Answer this question clearly and helpfully:")
        
        if decision["function"] == "get_mastery":
            result = asyncio.run(get_mastery(defaultname, defaulttag, decision.get("number", "10")))
            #print(result) #for debug only
            return send_to_ai(result, f"Tell this player his top {decision.get('number', "10")} highest mastery champions, list all of them, be clear and concise:")
            
        elif decision["function"] == "get_summoner":
            result = asyncio.run(get_summoner(defaultname, defaulttag))
            return send_to_ai(result, "Present this summoner profile information in a concise way, unless he specified his level or other specific info, in that case only tell the said info")

        elif decision["function"] == "get_stats":
            result = asyncio.run(get_stats(defaultname, defaulttag, decision.get("numberGames", "15"), decision.get("champ")))
            return send_to_ai(result, f"Use only the dictionnary returned by the function(get_stats). Do NOT invent values, just tell to the user the resume (based on this fact : More the kda is high with more of games, 'the more he plays good the champion and he is really reliable on this champion , the user can play well several champions, with the resume say to the user the statistic to prove him' ) of the statistics his average of kda per champion for the last {decision.get("numberGames")}, if the champ is specified only give him his kd for this champ and ignore all others, never return any code")
        
        elif decision["function"] == "global_WR":
            wr = decision.get("wr")
            tier = decision.get("tier")
            rank = decision.get("rank")
            result = asyncio.run(global_WR(defaultname, defaulttag))

            return send_to_ai(result, f"Show the user in a concise way his RANKED_SOLO_5x5 winrate, his RANKED_SOLO_5x5 tier and his RANKED_SOLO_5x5 rank , nothing else, no code")
            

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

=======
>>>>>>> df8c18ca7cb3b1a58b156f61431ccf107283b4b0:main.py
        else:
            raise ValueError("No user input")
    except Exception as e:
        return e

    #print(f"[DEBUG] AI decided: {decision}")

    # Execute the right function depending on situation
    global defaultname, defaulttag

    print("THATS MY NAME ==="+defaulttag, defaultname)
    if decision.get("name") and decision.get("tag"):
        defaultname = decision["name"]
        defaulttag = decision["tag"]
        print("THATS MY NEW NAME ==="+defaulttag, defaultname)

    
    if decision["function"] == "get_general":
        return send_to_ai(decision["question"], "You are a League of Legends coach. Answer this question clearly and helpfully:")
    
    if decision["function"] == "get_mastery":
        try:
            result = await get_mastery(defaultname, defaulttag, decision.get("number", "10"))
        except Exception as e:
            return e
        #print(result) #for debug only
        return send_to_ai(result, f"Tell this player his top {decision.get('number', "10")} highest mastery champions, list all of them, be clear and concise:")
        
    elif decision["function"] == "get_summoner":
        try:
            result = await get_summoner(defaultname, defaulttag)
        except Exception as e:
            return e
        return send_to_ai(result, "Present this summoner profile information in a concise way, unless he specified his level or other specific info, in that case only tell the said info")

    elif decision["function"] == "get_stats":
        try:
            result = await get_stats(defaultname, defaulttag, decision.get("numberGames", "15"), decision.get("champ"))
        except Exception as e:
            return e
        return send_to_ai(result, f"Use only the dictionnary returned by the function(get_stats). Do NOT invent values, just tell to the user the resume (based on this fact : More the kda is high with more of games, 'the more he plays good the champion and he is really reliable on this champion , the user can play well several champions, with the resume say to the user the statistic to prove him' ) of the statistics his average of kda per champion for the last {decision.get("numberGames")}, if the champ is specified only give him his kd for this champ and ignore all others, never return any code")

    elif decision["function"] == "get_matchup":
        champ = decision.get("champion")
        mode = decision.get("mode", "against")  # was otherwise impossible to make the AI differ between giving info on how to play against or with
        try:
            data = get_champion_info(champ)
        except Exception as e:
            return e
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

        
if __name__ == "__main__":
    header()
    asyncio.run(input_loop())
    
