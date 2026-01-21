import random

def refine_ore(ore_type: str, tier: int, player_quality_bonus: float = 0.0) -> dict:
    """
    Refines ore into an ingot and assigns a purity score.
    :param ore_type: The base ore type.
    :param tier: Material tier (affects potential purity cap).
    :param player_quality_bonus: Additive bonus from talents, skills, etc.
    """
    # Base roll
    base_min = 0.4
    base_max = 0.9
    purity = random.uniform(base_min, base_max)

    # Player bonus
    purity += player_quality_bonus

    # Tier bonus (higher tiers can potentially be refined better)
    purity += tier * 0.02  # example: +2% per tier

    # Clamp to 1.0 max
    purity = max(0.0, min(1.0, purity))

    return {
        "type": ore_type,
        "tier": tier,
        "purity": round(purity, 3)
    }