from pyke import Continent, DataDragon, Pyke, Region 
from dotenv import load_dotenv
import os

load_dotenv()
API_KEY = os.getenv("RIOT_API_KEY")

async def get_summoner(name, tag) -> None:
    async with Pyke(API_KEY) as api:
        # Get the uuid (basically id for game/player)
        account = await api.account.by_riot_id(Continent.EUROPE, name, tag)

        # Now we can get our summoner data
        summoner = await api.summoner.by_puuid(Region.EUW, account["puuid"])

        # Now that we have our summoner data we can get things like our profile icon id and summoner level
       
        return f"{account['gameName']}#{account['tagLine']} is level {summoner['summonerLevel']}."
    
