from math import sqrt
from src.assets import BallDrawDTO, IEntity, Vector2, Vector2Float


class Ball(IEntity):
    def __init__(self, pos: Vector2Float, vel: Vector2Float, rad: float, color, mass: float = None) -> None: # type: ignore
        self.type = "circle"

        self.pos = pos
        self.vel = vel
        self.rad = rad
        self.mass = mass if mass is not None else (rad ** 2)

        self.color = color

    def updatePos(self):
        self.pos.x += self.vel.x
        self.pos.y += self.vel.y

    def pointInCirc(self, point: Vector2) -> bool:
        distance = sqrt((self.pos.x - point.x) ** 2 + (self.pos.y - point.y) ** 2)
        return distance <= self.rad

    @property
    def stats(self): # type: ignore
        return BallDrawDTO(
            Vector2(int(self.pos.x),int(self.pos.y)),
            self.color, 
            int(self.rad)
        )


class PhysicCore:
    def __init__(self) -> None:
        self.objects: list[IEntity] = []

    def updatePos(self):
        for obj in self.objects:
            obj.updatePos()
        self.resolveCollisions()

    def resolveCollisions(self):
        n = len(self.objects)
        for i in range(n):
            for j in range(i + 1, n):
                obj1 = self.objects[i]
                obj2 = self.objects[j]
                if obj1.type == "circle" and obj2.type == "circle":
                    self.circleColide(obj1, obj2)

    def update(self):
        self.updatePos()
        self.resolveCollisions()

    def circleColide(self, circle1: Ball, circle2: Ball):
        dx = circle1.pos.x - circle2.pos.x
        dy = circle1.pos.y - circle2.pos.y

        distance = sqrt(dx ** 2 + dy ** 2)
        min_dist = circle1.rad + circle2.rad

        if distance < min_dist and distance > 0:
            nx = dx / distance
            ny = dy / distance

            inv_mass1 = 1 / circle1.mass if circle1.mass > 0 else 0
            inv_mass2 = 1 / circle2.mass if circle2.mass > 0 else 0
            total_inv_mass = inv_mass1 + inv_mass2

            if total_inv_mass == 0:
                return

            overlap = min_dist - distance
            correction = overlap / total_inv_mass
            circle1.pos.x += nx * correction * inv_mass1
            circle1.pos.y += ny * correction * inv_mass1
            circle2.pos.x -= nx * correction * inv_mass2
            circle2.pos.y -= ny * correction * inv_mass2

            # 3. Относительная скорость вдоль нормали
            dvx = circle1.vel.x - circle2.vel.x
            dvy = circle1.vel.y - circle2.vel.y
            vel_along_normal = dvx * nx + dvy * ny

            if vel_along_normal > 0:
                return

            # 4. Расчёт импульса для упругого удара
            e = 1.0
            j = -(1 + e) * vel_along_normal / total_inv_mass

            impulse_x = j * nx
            impulse_y = j * ny

            circle1.vel.x += impulse_x * inv_mass1
            circle1.vel.y += impulse_y * inv_mass1
            circle2.vel.x -= impulse_x * inv_mass2
            circle2.vel.y -= impulse_y * inv_mass2
