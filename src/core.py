from abc import ABC
from math import sqrt
from src.assets import BallDrawDTO, IEntity, Vector2, Color
#from asets import BallDrawDTO, IEntity, Vector2, Color


class Ball(IEntity):
    def __init__(self,pos,vel,rad,color) -> None:
        self.type = "circle"
        self.pos = pos
        self.vel = vel
        self.color = color
        self.rad = rad

    def pointInCirc(self,point:Vector2):
        distance = sqrt((self.pos.x - point.x) ** 2 + (self.pos.y - point.y) ** 2)

        if (distance > self.rad): return False
        return True

    @property
    def stats(self):
        return BallDrawDTO(self.pos,self.color,self.rad)

class PhysicCore:
    def __init__(self) -> None:
        self.objects : list[IEntity] = []

    def updatePos(self):
        for obj in self.objects:
            obj.updatePos()