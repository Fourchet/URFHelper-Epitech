import asyncio
import os

from dotenv import load_dotenv

from pyke import Continent, DataDragon, Pyke, Region

load_dotenv()
API_KEY = os.getenv("RIOT_API_KEY")


async def main() -> None:
    async with (
        Pyke(API_KEY, print_url=True) as api,
        DataDragon(print_url=True) as ddragon,
    ):
        # Get your account PUUID
        account = await api.account.by_riot_id(Continent.EUROPE, "KALI YUGA", "PLUTO")

        # Get your champion masteries
        masteries = await api.champion_mastery.masteries_by_puuid(
            Region.EUW, account["puuid"]
        )

        # Get champion data from Data Dragon
        champions = await ddragon.champion.get_all("en_GB")

        # Print your top 10 champions
        for mastery in masteries[:10]:
            for champion_name, champion_data in champions["data"].items():
                if int(champion_data["key"]) == mastery["championId"]:
                    print(f"Champion Name: {champion_name}")

            print(f"Champion ID: {mastery['championId']}")
            print(f"Champion Level: {mastery['championLevel']}")
            print(f"Champion Points: {mastery['championPoints']}")

            print("-" * 50)

        # Total mastery score
        score = await api.champion_mastery.score_by_puuid(Region.EUW, account["puuid"])
        print(f"Player's total champion mastery score: {score}")


if __name__ == "__main__":
    asyncio.run(main())