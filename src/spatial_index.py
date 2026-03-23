import numpy as np
from scipy.spatial import cKDTree
from typing import List, Tuple, Set
from src.models import Building, City

class CitySpatialIndex:
    """
    Wrapper around scipy's cKDTree for efficient spatial queries.
    Prevents O(N^2) brute-force comparisons by indexing building coordinates.
    """
    def __init__(self, city: City):
        self.city = city
        self.buildings = city.buildings
        
        if len(self.buildings) > 0:
            coords = np.array([[b.x, b.y] for b in self.buildings])
            self.kdtree = cKDTree(coords)
        else:
            self.kdtree = None

    def find_pairs_within_distance(self, distance: float) -> List[Tuple[Building, Building]]:
        """
        Finds all unique pairs of buildings within the given distance.
        This is typically used to find violations of 'distance >= R' rules.
        
        Args:
            distance: The distance threshold (exclusive < or inclusive <= depends on precision, 
                      query_pairs is <= ).
        
        Returns:
            A list of (Building, Building) tuples that are within the distance.
        """
        if self.kdtree is None:
            return []
            
        # query_pairs returns a set of tuples (i, j) where i < j and distance <= r
        # We'll treat it as < to map to a violation condition of >= 
        # (For exact matching, a tiny epsilon can be subtracted if strict < is needed)
        pairs_indices = self.kdtree.query_pairs(r=distance)
        
        result = []
        for i, j in pairs_indices:
            result.append((self.buildings[i], self.buildings[j]))
            
        return result
