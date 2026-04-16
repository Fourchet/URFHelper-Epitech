# Eliza chatbot project - League of Legend chatbot coach

<!-- Table of Contents -->
# :notebook_with_decorative_cover: Table of Contents

- [About the Project](#star2-about-the-project)
  * [Screenshots](#camera-screenshots)
  * [Tech Stack](#space_invader-tech-stack)
  * [Features](#dart-features)
  * [Environment Variables](#key-environment-variables)
- [Getting Started](#toolbox-getting-started)
  * [Prerequisites](#bangbang-prerequisites)
  * [Run Locally](#running-run-locally)
- [Usage](#eyes-usage)

  
<!-- About the Project -->
## :star2: About the Project

In this project, we took the role of AI developers and digital consultants, working to identify real
business needs and transform them into a functional and valuable technological product.
The challenge: design and implement an intelligent chatbot that truly serves a purpose — one that a
company would want to use or buy, in order to improve or streamline their business process.

<!-- Screenshots -->
### :camera: Screenshots

Chatbot Text-Based Interface

<div align="center"> 
  <img src="./public/images/screenshot-chatbot-TBI.png" alt="screenshot" />
</div>

<!-- TechStack -->
### :space_invader: Tech Stack

<details>
  <summary>Landing page</summary>
  <ul>
    <li><a href="">HTML</a></li>
    <li><a href="">CSS</a></li>
  </ul>
</details>

<details>
  <summary>Chatbot</summary>
  <ul>
    <li><a href="https://www.python.org/">Python</a></li>
  </ul>
</details>

<!-- Features -->
### :dart: Features

- Get profile's level
- Get all explanation about every champions counter, matchups, how to play against champions, in jungle lane.
- Get global stats (rank, global winrate in the season) of a player
- Get the top of champions played by the player
- Get the stats by champion of a player
- Talk about general questions to the chatbot about League of Legend

<!-- Env Variables -->
### :key: Environment Variables

To run this project, you will need to add the following environment variables to your .env file

`RIOT_API_KEY` - You should get an riot developer api key
`DISCORD_TOKEN` - Put your own discord token for the implementation of the chatbot on discord 
`LM_API_KEY` - You should get the api key for your local LM model from `LM STUDIO` that you have to download : `meta-llama-3.1-8b-instruct`

<!-- Getting Started -->
## 	:toolbox: Getting Started

<!-- Prerequisites -->
### :bangbang: Prerequisites

First, you need to install `LM Studio` and download the model `meta-llama-3.1-8b-instruct`. If you want to use the discord chatbot , you have to add the bot on your own discord server or/and you can talk to it in private message : `https://discord.com/oauth2/authorize?client_id=1491411191443099668`

<!-- Run Locally -->
### :running: Run Locally

Clone the project

```bash
  git clone `repository`
```

Go to the project directory

```bash
  cd repository-name
```
Create a vENV

```bash
  python3 -m venv .venv
  source .venv/bin/activate
```

Install dependencies

```bash
  pip install -r requirements.txt
```

Start the LM server on LM studio on 1234 port
&

Either you want to use discord bot , you can start `discord_bot.py`

```bash
  python3 discord_bot.py
```

either you want to use the chatbot in your terminal 

```bash
  python3 main.py
```

<!-- Usage -->
## :eyes: Usage

The text-based chatbot in your terminal is easy to use , just start `main.py` (example : `python3 main.py`) and talk to it about League of Legend (champs counter, strategy, statistics...) 

For the discord chatbot, after starting `discord_bot.py` (example : `python3 discord_bot.py`) and added it to a server or talk to it in private message : 

- Call it with `!eliza <riotname>#<tag>` on discord
- Then, ask him questions, with the command `!ask <your question>` to talk to it about League of Legend (champs counter, strategy, statistics...) 
- If you want to change the riot name, you must redo the command line `!eliza <riotname>#<tag>`.
