##
## EPITECH PROJECT, 2026
## eliza
## File description:
## bot
##
import discord as dis
from discord.ext import commands
import pykeapi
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
        False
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
async def eliza(ctx, arg):
    print("caac")
    riot_id = arg
    if not is_riot_id_valid(riot_id):
        print(riot_id)
        print("please enter a valid riot id")
        return
    is_active == True
    await ctx.send('ready to help')
    return

@bot.command()
async def test(ctx, *args):
    input = " ".join(args)
    await ctx.send(await pykeapi.main_loop(user_input_param=input))

bot.run(token)
