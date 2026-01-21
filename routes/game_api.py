# routes/game_api.py
# Handles generation and retrieval of materials and resource trees

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, List, Tuple, Optional
from crafting.material_properties import generate_material_properties
import random
import hashlib
import json

router = APIRouter()

# ------------------------
# CONFIGURATION CONSTANTS
# ------------------------
TIER_CAP = 5
BASE_MATERIALS = ["iron", "copper", "gold"]
MATERIALS_PER_TIER = {
    1: (1, 3),  # min, max combinations for tier 1
}
COMBINATION_CHANCES = {
    1: 0.2,
    2: 0.15,
    3: 0.12,
    4: 0.08,
    5: 0.05,
}

# -------------------
# DATA STRUCTURES
# -------------------
class Material(BaseModel):
    name: str
    tier: int
    components: Optional[List[Tuple[str, int]]] = None  # [(material, ratio), ...]
    properties: Optional[dict] = None # Added for properties

resource_trees: Dict[str, Dict[str, Material]] = {}  # seed -> material_id -> Material


# ------------------
# UTILITY FUNCTIONS
# ------------------
def hash_combo(seed: str, mats: Tuple[str, str], ratio: Tuple[int, int], tier: int):
    m1, m2 = sorted(mats)
    r1, r2 = sorted(ratio)
    key = f"{seed}_{m1}_{m2}_{r1}_{r2}_{tier}"
    return hashlib.sha256(key.encode()).hexdigest()[:8]

def generate_material_name(seed: str, id_str: str):
    rng = random.Random(f"{seed}-{id_str}")
    syllables = ["zul", "dra", "mir", "von", "tar", "kel", "rax", "bel", "gorn"]
    return rng.choice(syllables).capitalize() + rng.choice(syllables)


# ------------------
# MAIN ROUTE
# ------------------
@router.get("/generate/{seed}")
async def generate_resource_tree(seed: str):
    random.seed(seed)
    materials: Dict[str, Material] = {}

    # Tier 0 materials
    for name in BASE_MATERIALS:
        mat_id = hash_combo(seed, (name, name), (5, 5), 0)
        props = generate_material_properties(mat_id, 0) #added props for properties
        materials[mat_id] = Material(name=name, tier=0, properties=props) #added properties

    # Generate combinations tier by tier
    tier = 1
    while tier <= TIER_CAP:
        found_this_tier = 0
        attempts = 0
        min_required, _ = MATERIALS_PER_TIER.get(tier, (0, float("inf")))
        max_attempts = 500

        while attempts < max_attempts:
            all_mats = list(materials.items())
            mat1_id, mat1 = random.choice(all_mats)
            mat2_id, mat2 = random.choice(all_mats)
            if mat1_id == mat2_id:
                attempts += 1 #added with new properties code
                continue

            highest_tier = max(mat1.tier, mat2.tier)
            if highest_tier >= tier:
                attempts +=1 #added with new properties code
                continue  # enforce ascending tier

            r1 = random.randint(1, 9)
            r2 = 10 - r1

            combo_id = hash_combo(seed, (mat1_id, mat2_id), (r1, r2), tier)
            if combo_id in materials:
                attempts += 1
                continue

            chance = COMBINATION_CHANCES.get(tier, 0.05)
            if found_this_tier < min_required or random.random() < chance:
                name = generate_material_name(seed, combo_id)

                # --- Collect parent properties & purities for alloy generation ---
                parent_props = [mat1.properties, mat2.properties]
                parent_purities = {
                    mat1.name: (mat1.properties["purity"], r1),
                    mat2.name: (mat2.properties["purity"], r2)
                }

                # Generate alloy properties
                props = generate_material_properties(
                    seed=combo_id,
                    tier=tier,
                    parent_props=parent_props,
                    parent_purities=parent_purities
                )

                #Continue with materials generation
                materials[combo_id] = Material(
                    name=name,
                    tier=tier,
                    components=[(mat1_id, r1), (mat2_id, r2)],
                    properties=props
                )
                found_this_tier += 1

            attempts += 1

        tier += 1

    resource_trees[seed] = materials
    return {"materials": [m.dict() for m in materials.values()]}

@router.get("/materials/{seed}")
async def get_materials(seed: str):
    tree = resource_trees.get(seed)
    if not tree:
        return {"error": "Seed not yet generated. Use /generate/{seed} first."}
    return { "materials": [m.dict() for m in tree.values()] }
