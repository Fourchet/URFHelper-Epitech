from pyke import Continent, DataDragon, Pyke, Region 
from dotenv import load_dotenv
import os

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