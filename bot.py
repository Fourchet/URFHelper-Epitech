##
## EPITECH PROJECT, 2026
## eliza
## File description:
## bot
##
import discord as dis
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

@client.event
async def on_ready():
    print("ready")

@client.event
async def on_message(message):
    input:str = ""
    riot_id:str = ""
    if message.content.startswith("!eliza") and not is_active:
        riot_id = message.content.split()[1]
        if not is_riot_id_valid(riot_id):
            print(riot_id)
            print("please enter a valid riot id")
            return
        is_active == True
        await message.channel.send('ready to help')
        return
    input = message.content
    print(message.content)
    #input += " "
    #input += riot_id
    await message.channel.send(pykeapi.main_loop(user_input=message.content))

client.run(token)
