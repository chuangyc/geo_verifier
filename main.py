import os
import sys

# Ensure the root folder is part of the sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.mock_data import generate_mock_city
from src.engine import RuleEngine
from src.visualizer import visualize_city

def main():
    print("Generating mock city data...")
    city = generate_mock_city(num_buildings=50, grid_size=100.0)
    print(f"City generated with {len(city.buildings)} buildings.")

    print("\nInitializing Rule Engine and Spatial Index...")
    engine = RuleEngine(city)

    # A ruleset to test
    rules = [
        # Two buildings of the same color must be at least 15 units apart.
        "when A.color == B.color then distance(A, B) >= 15.0",
        
        # Two wooden buildings cannot be assigned to 'City' ownership at the same time if they are close.
        "when A.material == 'wood' && B.material == 'wood' && distance(A, B) < 20.0 then A.owner != B.owner"
    ]

    all_violations = []

    for rule_str in rules:
        print(f"\nEvaluating Rule: {rule_str}")
        try:
            violations = engine.evaluate_rule(rule_str)
            print(f"Found {len(violations) // 2} violating pairs! (Bi-directional)")
            # De-duplicate bi-directional violations for visualization
            seen_pairs = set()
            unique_v = []
            for v in violations:
                pair = tuple(sorted([v.b1.id, v.b2.id]))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    unique_v.append(v)
                    print(f"  -> Collision between {v.b1.id} and {v.b2.id}")
                    
            all_violations.extend(unique_v)
        except Exception as e:
            print(f"Error evaluating rule '{rule_str}': {e}")

    output_path = os.path.join(os.path.dirname(__file__), "city_visualization.html")
    print(f"\nGenerating visualization -> {output_path}")
    visualize_city(city, all_violations, output_file=output_path)

if __name__ == "__main__":
    main()
