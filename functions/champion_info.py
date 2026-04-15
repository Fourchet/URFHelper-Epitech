import json

with open("public/docs/jungle_handbook.json") as f:
    JUNGLE_HANDBOOK = json.load(f)

def get_champion_info(champion_name):
    for entry in JUNGLE_HANDBOOK:
        if entry["champion"].lower() == champion_name.lower():
            return entry
    return None