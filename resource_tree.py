import hashlib
import json
from collections import defaultdict
from itertools import combinations
from config import WORLD_SEED
from material_properties import generate_material_properties

# --- Deterministic Hash Helpers ---
def deterministic_hash(*args, seed="default-seed"):
    data = "|".join(map(str, args)) + "|" + str(seed)
    return hashlib.sha256(data.encode()).hexdigest()

def deterministic_float(*args, seed="default-seed"):
    h = deterministic_hash(*args, seed=seed)
    return int(h[:8], 16) / 0xFFFFFFFF

# --- Core Classes ---
class Material:
    def __init__(self, name, tier, components=None):
        self.name = name
        self.tier = tier
        self.components = components  # [(material_name, qty), ...]
        self.properties = {}

    def __repr__(self):
        return f"Material(name={self.name}, tier={self.tier})"

class DeterministicResourceTree:
    def __init__(self, tier_cap=5, seed="default-seed"):
        self.tier_cap = tier_cap
        self.seed = seed
        self.materials = {}      # name -> Material
        self.combinations = {}   # (mat1, mat2, ratio) -> result

    # ------------------------
    # BASE MATERIALS
    # ------------------------
    def add_base_materials(self, base_materials):
        for name in base_materials:
            mat = Material(name, 0)
            mat.properties = generate_material_properties(
                seed=f"{self.seed}-{name}",
                tier=0,
                is_alloy=False
            )
            self.materials[name] = mat

    # ------------------------
    # GENERATION
    # ------------------------
    def generate_all(self, tier_chances, min_combinations_per_tier=6):
        for tier in range(self.tier_cap):
            parents = [m for m in self.materials.values() if m.tier == tier]
            next_tier = tier + 1
            if next_tier > self.tier_cap:
                break

            combos = list(combinations(parents, 2))
            created = 0

            for mat1, mat2 in combos:
                for r1 in range(1, 10):
                    r2 = 10 - r1

                    key = self._combination_key(mat1.name, mat2.name, (r1, r2))
                    if key in self.combinations:
                        continue

                    roll = deterministic_float(
                        mat1.name, mat2.name, r1, r2, next_tier, seed=self.seed
                    )

                    chance = tier_chances.get(next_tier, 0.2)
                    if created < min_combinations_per_tier:
                        chance = min(1.0, chance * 3)

                    if roll < chance:
                        self._create_material(next_tier, mat1, mat2, r1, r2)
                        created += 1

    # ------------------------
    # INTERNALS
    # ------------------------
    def _combination_key(self, name1, name2, ratio):
        items = sorted([(name1, ratio[0]), (name2, ratio[1])])
        return (items[0][0], items[1][0], (items[0][1], items[1][1]))

    def _create_material(self, tier, mat1, mat2, r1, r2):
        combo_hash = deterministic_hash(mat1.name, mat2.name, r1, r2, tier, seed=self.seed)
        mat_id = combo_hash[:6]
        name = f"Mat_{tier}_{mat_id}"

        if name in self.materials:
            return self.materials[name]

        components = [(mat1.name, r1), (mat2.name, r2)]

        # ---- Parent data for properties ----
        parent_props = [mat1.properties, mat2.properties]
        parent_purities = {
            mat1.name: (mat1.properties["purity"], r1),
            mat2.name: (mat2.properties["purity"], r2),
        }

        props = generate_material_properties(
            seed=f"{self.seed}-{name}",
            tier=tier,
            parent_props=parent_props,
            parent_purities=parent_purities,
            is_alloy=True
        )

        mat = Material(name, tier, components)
        mat.properties = props

        self.materials[name] = mat
        self.combinations[(mat1.name, mat2.name, (r1, r2))] = mat
        return mat

    # ------------------------
    # OUTPUT
    # ------------------------
    def display_tree(self):
        return {
            "materials": {
                name: {
                    "tier": mat.tier,
                    "components": mat.components,
                    "properties": mat.properties
                }
                for name, mat in self.materials.items()
            },
            "combinations": {
                f"{a}+{b}@{r1}:{r2}": result.name
                for (a, b, (r1, r2)), result in self.combinations.items()
            }
        }

# ------------------------
# PUBLIC ENTRY POINT
# ------------------------
def generate_resource_tree(
    base_materials=None,
    tier_chances=None,
    tier_cap=5,
    seed=WORLD_SEED,
    output_file=None
):
    if base_materials is None:
        base_materials = ["Iron", "Copper", "Gold"]
    if tier_chances is None:
        tier_chances = {1: 0.2, 2: 0.1, 3: 0.05, 4: 0.01, 5: 0.005}

    tree = DeterministicResourceTree(tier_cap=tier_cap, seed=seed)
    tree.add_base_materials(base_materials)
    tree.generate_all(tier_chances=tier_chances)

    output = tree.display_tree()

    if output_file:
        with open(output_file, "w") as f:
            json.dump(output, f, indent=4)

    return output

if __name__ == "__main__":
    generate_resource_tree(output_file="resource_tree.json")
