from abc import ABC
from dataclasses import dataclass
from pydantic import BaseModel, Field, ConfigDict

@dataclass
class Vector2:
    x : int
    y : int

@dataclass
class Vector2Float:
    x : float
    y : float

class Color(BaseModel):
    model_config = ConfigDict(frozen=True)

    r: int = Field(default=0, ge=0, le=255)
    g: int = Field(default=0, ge=0, le=255)
    b: int = Field(default=0, ge=0, le=255)

@dataclass(frozen=True)
class DrawDataDTO:
    pos : Vector2
    color : Color

class IEntity(ABC):
    pos : Vector2Float
    vel : Vector2Float
    color : Color
    type : str

    def updatePos(self):
        self.pos.x += self.vel.x
        self.pos.y += self.vel.y

    def stats(self) -> DrawDataDTO: 
        return DrawDataDTO(Vector2(int(self.pos.x),int(self.pos.y)),self.color)

@dataclass(frozen=True)
class BallDrawDTO(DrawDataDTO):
    rad : int

@dataclass(frozen=True)
class TringleDrawDTO(DrawDataDTO):
    vertex : tuple[Vector2, Vector2, Vector2]
