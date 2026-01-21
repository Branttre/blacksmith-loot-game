Game Intent: Create a crafting RPG, where material discovery acts as the typical loot system for action RPGs.
Instead of killing monsters to find loot, and higher level monsters for rarer loot, you combine materials to create 
alloys, and combine higher tier alloys for more powerful materials.

Gameplay and Story: Material discovery and crafting is "what you do"
Why (story?): You select a champion in the beginning of the game who you equip for each of his different quests
OR 
You meet many different characters, sometimes at odds with each other, sometimes not, and choose between the two
who you will make equipment for.

Both would be fun to create stories for, the champion option may be more appealing for "power progression" purposes
for people who want to equip their hero with cool equipment. Unless there is a way to make the blacksmith character 
himself feel more powerful (talent trees, equipment you craft for yourself (hammer, anvil, apron?))

Features
Deterministic Seed for generating material tree / world means every world creates a unique tree of materials with 
property stats unique to that world, and unique combinations of materials to discover alloys in each world.

Single player or MMO, based on seed word used. Players using the same seed will play in the same world. Materials
discovered in a world will be named by the discoverer and stored, so there is a race to discover materials in a
world (if playing in a world with others).

Could create world events where two factions (or more) exist, and based on who the blacksmiths of the world craft 
more for, or better equipment for (or some combination of the two), one faction "wins" and another loses, progresses 
a global story, potentially changes other things in the world.

Game Layout:

project_root/
│
├── main.py                         # 🚪 Entry point — launches the FastAPI app
│
├── material_properties.py          # 🧪 Central list of core material properties (used globally)
│
├── resource_tree.py                # 🌱 Legacy: Original material tree generator (deterministic) -KEEP?
│
├── resource_tree_random.py         # 🌱 Newer: Randomized version for dynamic material trees -DELETE?
│
├── routes/                         # 📡 API endpoint logic lives here
│   ├── game_api.py                 # 🎮 Core game logic (discovery, seeding, stat generation, etc.)
│   └── discovery_api.py            # 🔍 Endpoint for triggering material discovery (might be merged later)
│
├── requirements.txt                # 📦 Python dependencies (FastAPI, Uvicorn, etc.)
│
└── README.md (optional)            # 📘 Project overview and instructions

File Roles Explained
main.py
    Role: Starts your FastAPI app.

    Responsibility: Loads API routes from routes/ and launches the server.

    Contains: FastAPI app initialization and route inclusion.

routes/game_api.py
    Role: Core logic hub for your game's backend.

    Responsibility:

    Handles material generation using seeded combinations.

    Exposes endpoints like /discover_material.

    Will soon include stat generation logic.

    Uses: Will import from material_properties.py, possibly from resource_tree_random.py.

routes/discovery_api.py
    Role: Currently for material discovery via API.

    Responsibility:

    May duplicate some logic from game_api.py.

    May eventually be merged into game_api.py for clarity and centralization.

resource_tree.py (deterministic) KEEP?.
    Role: Original material tree generator.

    Responsibility:

    Uses fixed rules to determine how base materials combine.

    May produce consistent results with a given seed.

    May be deprecated in favor of the more dynamic version.

resource_tree_random.py (active/dynamic) DELETE?
    Role: Generates the material combination tree randomly based on a seed.

    Responsibility:

    Core mechanic for material discovery.

    Given a world seed, produces consistent but unique results.

    Used by: game_api.py when players try to combine materials.

material_properties.py (new)
    Role: Central reference for defining the properties every material has.

    Responsibility:

    Holds the list CORE_MATERIAL_PROPERTIES.

    May later include helper functions like property inheritance logic.

    Used by: game_api.py when determining properties of a discovered material.

🔄 How They Interact
Here's a simplified interaction flow:

User ➜ Frontend ➜ FastAPI Route (e.g. /discover_material)
         │
         ▼
  game_api.py (logic layer)
         │
         ├── Uses resource_tree_random.py for tier-based material discovery
         ├── Will use material_properties.py to assign stats to new materials
         ▼
  Returns material name + properties


  TO RUN:
1: Activate venv
    .\venv\Scripts\Activate.ps1

2: Start the FastAPI server
    uvicorn main:app --reload

3: Open browser
    http://127.0.0.1:8000/docs