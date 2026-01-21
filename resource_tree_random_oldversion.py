import hashlib
import json
from collections import defaultdict
from itertools import combinations, product


# --- Deterministic Hash Helpers --- Old system?
def deterministic_hash(*args, seed="default-seed"):
    data = "|".join(map(str, args)) + "|" + str(seed)
    return hashlib.sha256(data.encode()).hexdigest()


def deterministic_float(*args, seed="default-seed"):
    h = deterministic_hash(*args, seed=seed)
    return int(h[:8], 16) / 0xFFFFFFFF


def deterministic_int(min_val, max_val, *args, seed="default-seed"):
    """Returns a deterministic integer between min_val and max_val (inclusive)"""
    return min_val + int(deterministic_float(*args, seed=seed) * (max_val - min_val + 1))


# --- Core Classes ---
class Material:
    def __init__(self, name, tier):
        self.name = name
        self.tier = tier

    def __repr__(self):
        return f"Material(name={self.name}, tier={self.tier})"


class DeterministicResourceTree:
    def __init__(self, tier_cap=5, seed="default-seed"):
        self.tier_cap = tier_cap
        self.seed = seed
        self.materials = {}  # name -> Material
        self.combinations = {}  # (mat1, mat2, ratio) -> result
        self.material_counter = defaultdict(int)  # track material naming per tier

    def add_base_materials(self, base_materials):
        for name in base_materials:
            self.materials[name] = Material(name, 0)

    def generate_all(self, tier_chances):
        for tier in range(self.tier_cap):
            current_materials = [m for m in self.materials.values() if m.tier == tier]
            next_tier = tier + 1
            if next_tier > self.tier_cap:
                break

            combos = list(combinations(current_materials, 2))
            for mat1, mat2 in combos:
                created = 0
                for ratio1 in range(1, 10):  # ratios from 1:9 to 9:1
                    ratio2 = 10 - ratio1
                    key = self._combination_key(mat1.name, mat2.name, (ratio1, ratio2))
                    chance = tier_chances.get(next_tier, 0.2)
                    roll = deterministic_float(mat1.name, mat2.name, ratio1, ratio2, next_tier, seed=self.seed)

                    # Force 1-3 combinations for tier 0
                    if tier == 0:
                        if created >= 3:
                            break
                        threshold = 1 / (len(combos) * 9) * 3  # Spread 3 across all possible combos
                        if roll < threshold:
                            result = self._create_material(next_tier, mat1.name, mat2.name, ratio1, ratio2)
                            self.combinations[key] = result
                            created += 1
                    elif roll < chance:
                        result = self._create_material(next_tier, mat1.name, mat2.name, ratio1, ratio2)
                        self.combinations[key] = result

    def _combination_key(self, name1, name2, ratio):
        # Sort names to ensure order irrelevance
        items = sorted([(name1, ratio[0]), (name2, ratio[1])], key=lambda x: x[0])
        names, ratios = zip(*items)
        return (names[0], names[1], ratios)

    def _create_material(self, tier, name1, name2, r1, r2):
        combo_hash = deterministic_hash(name1, name2, r1, r2, tier, seed=self.seed)
        mat_id = combo_hash[:6]  # use first 6 chars of hash
        name = f"Mat_{tier}_{mat_id}"
        if name not in self.materials:
            self.materials[name] = Material(name, tier)
        return self.materials[name]

    def display_tree(self):
        output = {
            "materials": {name: mat.tier for name, mat in self.materials.items()},
            "combinations": {
                f"{mat1}+{mat2}@{r1}:{r2}": result.name
                for (mat1, mat2, (r1, r2)), result in self.combinations.items()
            }
        }
        return output


# --- Generate an example tree ---
base_materials = ["Iron", "Copper", "Gold"]
tier_chances = {1: 0.4, 2: 0.3, 3: 0.2, 4: 0.1, 5: 0.05}
tree = DeterministicResourceTree(tier_cap=5, seed="fantasy-world-001")
tree.add_base_materials(base_materials)
tree.generate_all(tier_chances=tier_chances)
tree_output = tree.display_tree()
tree_output
