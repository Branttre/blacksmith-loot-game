# routes/discovery_api.py
# Handles naming, timestamps, coop/single logic for discovered materials

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Optional
from datetime import datetime
import hashlib

router = APIRouter()

# In-memory simulation of database (to be replaced by Supabase or persistent storage)
discoveries: Dict[str, Dict[str, Dict[str, str]]] = {}  # seed -> material_id -> {'name': str, 'player': str, 'timestamp': str}
coop_worlds: Dict[str, bool] = {}  # seed -> is_coop (True/False)


class DiscoveryInput(BaseModel):
    player: str
    material_id: str
    material_tier: int
    suggested_name: str
    timestamp: Optional[str] = None  # Optional client-supplied timestamp

class DiscoveryOutput(BaseModel):
    material_id: str
    name: str
    player: str
    timestamp: str
    was_named_by_you: bool


def deterministic_material_id(seed: str, name1: str, name2: str, r1: int, r2: int, tier: int):
    combined = f"{seed}_{name1}_{name2}_{r1}_{r2}_{tier}"
    return hashlib.sha256(combined.encode()).hexdigest()[:6]


@router.post("/world/{seed}/discover", response_model=DiscoveryOutput)
async def discover_material(seed: str, entry: DiscoveryInput):
    material_id = entry.material_id
    coop = coop_worlds.get(seed, False)

    if seed not in discoveries:
        discoveries[seed] = {}

    existing = discoveries[seed].get(material_id)
    timestamp = entry.timestamp or datetime.utcnow().isoformat()

    if existing:
        return DiscoveryOutput(
            material_id=material_id,
            name=existing['name'],
            player=existing['player'],
            timestamp=existing['timestamp'],
            was_named_by_you=(existing['player'] == entry.player)
        )

    if coop:
        discoveries[seed][material_id] = {
            'name': entry.suggested_name,
            'player': entry.player,
            'timestamp': timestamp
        }
    else:
        unique_id = f"{material_id}_{entry.player}"
        discoveries[seed][unique_id] = {
            'name': entry.suggested_name,
            'player': entry.player,
            'timestamp': timestamp
        }
        material_id = unique_id

    return DiscoveryOutput(
        material_id=material_id,
        name=entry.suggested_name,
        player=entry.player,
        timestamp=timestamp,
        was_named_by_you=True
    )


@router.post("/world/{seed}/set_mode")
async def set_coop_mode(seed: str, coop: bool):
    coop_worlds[seed] = coop
    return {"seed": seed, "coop": coop}


@router.get("/world/{seed}/materials")
async def get_materials_for_seed(seed: str):
    return discoveries.get(seed, {})
