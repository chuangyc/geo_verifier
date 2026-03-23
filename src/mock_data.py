import random
import uuid
from src.models import Building, City

COLORS = ["red", "blue", "green", "yellow", "purple"]
MATERIALS = ["wood", "brick", "concrete", "steel", "glass"]

def generate_mock_city(num_buildings: int = 50, grid_size: float = 100.0) -> City:
    """
    Generates a mock dataset of buildings distributed across a grid.
    Includes arbitrary properties 'height' and 'owner' to demonstrate extensibility.
    
    Args:
        num_buildings: Number of buildings to generate.
        grid_size: The bounding size of the 2D grid [0, grid_size].
    """
    random.seed(42) # Deterministic for testing
    buildings = []
    
    for _ in range(num_buildings):
        b = Building(
            id=str(uuid.uuid4())[:8],
            x=random.uniform(0, grid_size),
            y=random.uniform(0, grid_size),
            color=random.choice(COLORS),
            material=random.choice(MATERIALS),
            # Arbitrary extra properties testing the DSL mapping
            height=random.uniform(10.0, 100.0),
            owner=random.choice(["City", "Private"])
        )
        buildings.append(b)
        
    return City(buildings=buildings)
