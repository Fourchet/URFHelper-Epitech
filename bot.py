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

dotenv.load_dotenv()

token = os.getenv("DISCORD_TOKEN")

default_intents = dis.Intents.default()
default_intents.message_content = True

client = dis.Client(intents=default_intents)

@client.event
async def on_ready():
    print("ready")

@client.event
async def on_message(message):
    if message.content == "Hello":
        await pykeapi.main()
client.run(token)
