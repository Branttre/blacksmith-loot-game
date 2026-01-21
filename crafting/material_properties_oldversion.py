# material_properties.py

import random
from config import WORLD_SEED

# -----------------------
#  GLOBAL MATERIAL PROPERTIES
# -----------------------
CORE_PROPERTIES = {
    "strength": {
        "description": "Determines base weapon damage and armor defense. Higher is better.",
        "weight": 1.0,
        "direction": "high"
    },
    "weight": {
        "description": "Affects equipment encumbrance. Lower is better.",
        "weight": 1.0,
        "direction": "low"
    },
    "workability": {
        "description": "Ease of forging and shaping the material. Improves crafting success, reduces cost and failure.",
        "weight": 1.0,
        "direction": "high"
    },
    "magic_inertness": {
        "description": "Base magical potential. Higher values allow for more or stronger elemental effects when alloyed.",
        "weight": 1.0,
        "direction": "high"
    },
    "fire_imbuement": {
        "description": "Adds fire damage to weapons, or fire resistance to armor.",
        "weight": 1.0,
        "direction": "high"
    },
    "cold_imbuement": {
        "description": "Adds cold damage to weapons, or cold resistance to armor.",
        "weight": 1.0,
        "direction": "high"
    },
    "lightning_imbuement": {
        "description": "Adds lightning damage to weapons, or lightning resistance to armor.",
        "weight": 1.0,
        "direction": "high"
    },
    "chaos_imbuement": {
        "description": "Adds chaos damage to weapons, or chaos resistance to armor.",
        "weight": 1.0,
        "direction": "high"
    }
}

# -----------------------
#  PURITY SETTINGS
# -----------------------
BASE_MIN_PURITY = 0.4
BASE_MAX_PURITY = 0.9
EXTREME_SUCCESS_CHANCE = 0.05  # 5%
EXTREME_SUCCESS_BONUS = 0.05   # +5% purity
# WORLD_SEED          # Deterministic world seed for base purity, defined in config

# -----------------------
#  GENERATION SETTINGS (Tuning Knobs)
# -----------------------
BASE_MIN = 0.3  # Lowest possible starting roll for normal properties
BASE_MAX = 0.7  # Highest possible starting roll for normal properties

TIER_MULTIPLIER_PER_LEVEL = 0.05  # +5% per tier

NOISE_MIN = -0.05
NOISE_MAX = 0.05

PARENT_BLEND_NEW_MATERIAL_WEIGHT = 0.6
PARENT_BLEND_PARENT_AVG_WEIGHT = 0.4

VALUE_MIN = 0.0
VALUE_MAX = 1.0

# -----------------------
#  PURITY FUNCTIONS
# -----------------------
def calculate_base_purity(material_name: str) -> float:
    """Deterministic base purity for a material based on world seed."""
    random.seed(f"{WORLD_SEED}-{material_name}")
    return random.uniform(BASE_MIN_PURITY, BASE_MAX_PURITY)

def calculate_adjusted_purity(base_purity: float, player_bonus: float = 0.0) -> float:
    """Adjust base purity based on player skill, small randomness, and rare critical success."""
    purity = base_purity + player_bonus
    purity += random.uniform(-0.02, 0.02)  # small variance
    if random.random() < EXTREME_SUCCESS_CHANCE:
        purity += EXTREME_SUCCESS_BONUS
    return max(VALUE_MIN, min(VALUE_MAX, purity))

def combine_purities(components: dict) -> float:
    """
    Combine purities from multiple ingots into an alloy.
    components: { material_name: (purity, quantity) }
    Returns weighted average purity.
    """
    total_qty = sum(qty for _, qty in components.values())
    if total_qty <= 0:
        return 0.0
    weighted_sum = sum(purity * qty for purity, qty in components.values())
    return round(weighted_sum / total_qty, 3)

# -----------------------
#  PROPERTY GENERATION
# -----------------------
def generate_material_properties(seed: int, tier: int, player_bonus: float = 0.0,
                                 parent_props=None, parent_purities=None) -> dict:
    """
    Generates material properties + purity.

    seed: int - deterministic randomization
    tier: int - material tier
    player_bonus: float - player-specific purity bonus
    parent_props: list[dict] - parent property dicts for alloys
    parent_purities: dict - { material_name: (purity, quantity) }
    """
    random.seed(seed)
    props = {}

    # --- Purity Handling ---
    if parent_purities:  # Alloy
        base_purity = combine_purities(parent_purities)
        adjusted_purity = base_purity  # alloys don't re-roll purity
    else:  # Base material
        base_purity = calculate_base_purity(str(seed))
        adjusted_purity = calculate_adjusted_purity(base_purity, player_bonus)

    props["purity"] = round(adjusted_purity, 3)

    # --- Core Property Generation ---
    for name, meta in CORE_PROPERTIES.items():
        base = random.uniform(BASE_MIN, BASE_MAX)
        tier_multiplier = 1 + (tier * TIER_MULTIPLIER_PER_LEVEL)
        value = base * tier_multiplier
        value += random.uniform(NOISE_MIN, NOISE_MAX)
        value = max(VALUE_MIN, min(VALUE_MAX, value))

        if parent_props:
            parent_avg = sum(p.get(name, 0.5) for p in parent_props) / len(parent_props)
            value = (
                value * PARENT_BLEND_NEW_MATERIAL_WEIGHT
                + parent_avg * PARENT_BLEND_PARENT_AVG_WEIGHT
            )
        value = max(VALUE_MIN, min(VALUE_MAX, value))
        props[name] = round(value, 3)

    return props