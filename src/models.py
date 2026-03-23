from pydantic import BaseModel, ConfigDict
from typing import Dict, Any, List

class Building(BaseModel):
    """
    Strongly-typed model for a Building.
    Includes built-in spatial and descriptive attributes.
    Supports arbitrary extra properties via Pydantic extra='allow'.
    """
    model_config = ConfigDict(extra='allow')
    
    id: str
    x: float
    y: float
    color: str
    material: str

    def __getattr__(self, name: str) -> Any:
        """
        Allow dot-notation access to extra attributes dynamically added to the model.
        e.g. building.height (where height is an arbitrary extra property)
        """
        if self.__pydantic_extra__ is not None and name in self.__pydantic_extra__:
            return self.__pydantic_extra__[name]
        return super().__getattr__(name)

class City(BaseModel):
    """
    Container for all buildings in the city.
    """
    buildings: List[Building]
