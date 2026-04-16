##
## EPITECH PROJECT, 2026
## eliza
## File description:
## bot
##
import discord as dis
from discord.ext import commands
import main
import dotenv
import os

def is_riot_id_valid(id:str)->bool:
    if "#" not in id:
        return False
    id = id.split("#")
    print(id)
    if len(id[0]) < 3 or len(id[0]) > 16:
        return False
    if len(id[1]) < 3 or len(id[1]) > 5:
        return False
    return True

dotenv.load_dotenv()

is_active:bool = False
token:str = os.getenv("DISCORD_TOKEN")

default_intents = dis.Intents.default()
default_intents.message_content = True

client = dis.Client(intents=default_intents)
bot = commands.Bot(command_prefix='!', intents=default_intents)


riot_id = ""

@bot.command()
async def eliza(ctx, *,arg):
    global riot_id
    riot_id = arg
    if not is_riot_id_valid(riot_id):
        print(riot_id)
        print("Please enter a valid Riot ID")
        return await ctx.send("Please enter a valid Riot ID")
    global is_active
    is_active = True
    await ctx.send(f"Hey {riot_id} , I'm URFHelper ! Ask me anything with the command `!ask <your question>` and I will answer you :")
    return

@bot.command()
async def ask(ctx, *args):
    user_input = " ".join(args)
    global riot_id
    user_input += f" {riot_id}"
    print(user_input)
    response = await main.main_loop(user_input=user_input)
    if not response:
        return await ctx.send("I didn’t get response")
    await ctx.send(response[13:])

bot.run(token)
