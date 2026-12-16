from abc import ABC, abstractmethod
import pygame as pg
import sys
from src.assets import BallDrawDTO, IEntity, Vector2, Color, TringleDrawDTO

@abstractmethod
class IDrawer(ABC):
    def circle(self,data:BallDrawDTO) -> None: pass
    def update(self,objects:list[IEntity]) -> None: pass
    def tringle(self,data:TringleDrawDTO) -> None: pass


class PyGameDrawer(IDrawer):
    def __init__(self,windowSize:Vector2,windowColor:Color):
        self.window = pg.display.set_mode((windowSize.x,windowSize.y))

        self.color = windowColor
        self.clock = pg.time.Clock()

    def circle(self, data: BallDrawDTO) -> None:
        pg.draw.circle(
            self.window,
            (data.color.r, data.color.g, data.color.b),
            (data.pos.x, data.pos.y),
            data.rad
        )

    def tringle(self, data: TringleDrawDTO) -> None:
        pg.draw.polygon(
            self.window,
            (data.color.r, data.color.g, data.color.b),
            (
                (data.vertex[0].x, data.vertex[0].y),
                (data.vertex[1].x, data.vertex[1].y),
                (data.vertex[2].x, data.vertex[2].y)
            )
        )

    def drawOne(self,obj : IEntity):
        if (obj.type == "circle"):
            self.circle(obj.stats) # type: ignore
        elif (obj.type == "triangle"):
            self.tringle(obj.stats) # type: ignore

    def drawAll(self,objects:list[IEntity]):
        for obj in objects:
            self.drawOne(obj)

    def update(self,objects:list[IEntity]):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()
                break
            
        self.window.fill((
            self.color.r,
            self.color.g,
            self.color.b
        ))

        self.drawAll(objects)
            
        pg.display.flip()

        self.clock.tick(60)