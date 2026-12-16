from math import sqrt
from src.assets import BallDrawDTO, IEntity, TringleDrawDTO, Vector2, Vector2Float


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
            Vector2(int(self.pos.x), int(self.pos.y)),
            self.color,
            int(self.rad)
        )


class Tringle(IEntity):
    def __init__(self, pos: Vector2Float, vel: Vector2Float, points: tuple[Vector2Float, Vector2Float, Vector2Float], color, mass: float = None) -> None: # type: ignore
        self.type = "triangle"
        self.pos = pos
        self.vel = vel
        # Точки задаются как смещение относительно self.pos
        self.points = points
        self.color = color

        # Если масса не задана, считаем её по формуле площади треугольника
        if mass is not None:
            self.mass = mass
        else:
            p0, p1, p2 = points
            area = 0.5 * abs((p1.x - p0.x) * (p2.y - p0.y) - (p2.x - p0.x) * (p1.y - p0.y))
            self.mass = area if area > 0 else 1.0

    def updatePos(self):
        self.pos.x += self.vel.x
        self.pos.y += self.vel.y

    def get_world_points(self) -> list[Vector2Float]:
        return [Vector2Float(self.pos.x + p.x, self.pos.y + p.y) for p in self.points]

    @property
    def stats(self) -> TringleDrawDTO: # type: ignore
        world_pts = self.get_world_points()
        return TringleDrawDTO(
            Vector2(int(self.pos.x), int(self.pos.y)),
            self.color,
            tuple(map(lambda x: Vector2(int(x.x), int(x.y)), world_pts)) # type: ignore
        )


class PhysicCore:
    def __init__(self) -> None:
        self.objects: list[IEntity] = []

    def updatePos(self):
        for obj in self.objects:
            obj.updatePos()

    def update(self):
        self.updatePos()
        self.resolveCollisions()

    def resolveCollisions(self):
        n = len(self.objects)
        for i in range(n):
            for j in range(i + 1, n):
                obj1 = self.objects[i]
                obj2 = self.objects[j]

                if obj1.type == "circle" and obj2.type == "circle":
                    self.circlesColide(obj1, obj2) # type: ignore
                elif obj1.type == "circle" and obj2.type == "triangle":
                    self.circleTriangleColide(obj1, obj2) # type: ignore
                elif obj1.type == "triangle" and obj2.type == "circle":
                    self.circleTriangleColide(obj2, obj1) # type: ignore
                elif obj1.type == "triangle" and obj2.type == "triangle":
                    self.trianglesColide(obj1, obj2) # type: ignore

    def _applyImpulse(self, obj1: IEntity, obj2: IEntity, nx: float, ny: float, overlap: float):
        inv_mass1 = 1 / obj1.mass if obj1.mass > 0 else 0
        inv_mass2 = 1 / obj2.mass if obj2.mass > 0 else 0
        total_inv_mass = inv_mass1 + inv_mass2

        if total_inv_mass == 0 or overlap <= 0:
            return

        correction = overlap / total_inv_mass
        obj1.pos.x += nx * correction * inv_mass1
        obj1.pos.y += ny * correction * inv_mass1
        obj2.pos.x -= nx * correction * inv_mass2
        obj2.pos.y -= ny * correction * inv_mass2

        dvx = obj1.vel.x - obj2.vel.x
        dvy = obj1.vel.y - obj2.vel.y
        vel_along_normal = dvx * nx + dvy * ny

        if vel_along_normal > 0:
            return

        e = 1.0
        j = -(1 + e) * vel_along_normal / total_inv_mass

        impulse_x = j * nx
        impulse_y = j * ny

        obj1.vel.x += impulse_x * inv_mass1
        obj1.vel.y += impulse_y * inv_mass1
        obj2.vel.x -= impulse_x * inv_mass2
        obj2.vel.y -= impulse_y * inv_mass2

    def circlesColide(self, circle1: Ball, circle2: Ball):
        dx = circle1.pos.x - circle2.pos.x
        dy = circle1.pos.y - circle2.pos.y
        distance = sqrt(dx ** 2 + dy ** 2)
        min_dist = circle1.rad + circle2.rad

        if 0 < distance < min_dist:
            nx = dx / distance
            ny = dy / distance
            overlap = min_dist - distance
            self._applyImpulse(circle1, circle2, nx, ny, overlap)

    def circleTriangleColide(self, circle: Ball, triangle: Tringle):
        verts = triangle.get_world_points()
        axes = self._get_polygon_axes(verts)

        closest_vert = min(verts, key=lambda v: (v.x - circle.pos.x) ** 2 + (v.y - circle.pos.y) ** 2)
        vx = circle.pos.x - closest_vert.x
        vy = circle.pos.y - closest_vert.y
        v_len = sqrt(vx ** 2 + vy ** 2)
        if v_len > 0:
            axes.append((vx / v_len, vy / v_len))

        min_overlap = float("inf")
        best_axis = (0.0, 0.0)

        for ax, ay in axes:
            min_t, max_t = self._project_polygon(verts, ax, ay)
            center_proj = circle.pos.x * ax + circle.pos.y * ay
            min_c, max_c = center_proj - circle.rad, center_proj + circle.rad

            overlap = min(max_t, max_c) - max(min_t, min_c)
            if overlap <= 0:
                return

            if overlap < min_overlap:
                min_overlap = overlap
                best_axis = (ax, ay)

        nx, ny = best_axis
        tri_center_x = sum(v.x for v in verts) / 3
        tri_center_y = sum(v.y for v in verts) / 3
        if (circle.pos.x - tri_center_x) * nx + (circle.pos.y - tri_center_y) * ny < 0:
            nx, ny = -nx, -ny

        self._applyImpulse(circle, triangle, nx, ny, min_overlap)

    def trianglesColide(self, tri1: Tringle, tri2: Tringle):
        verts1 = tri1.get_world_points()
        verts2 = tri2.get_world_points()

        axes = self._get_polygon_axes(verts1) + self._get_polygon_axes(verts2)

        min_overlap = float("inf")
        best_axis = (0.0, 0.0)

        for ax, ay in axes:
            min1, max1 = self._project_polygon(verts1, ax, ay)
            min2, max2 = self._project_polygon(verts2, ax, ay)

            overlap = min(max1, max2) - max(min1, min2)
            if overlap <= 0:
                return

            if overlap < min_overlap:
                min_overlap = overlap
                best_axis = (ax, ay)

        nx, ny = best_axis
        c1_x = sum(v.x for v in verts1) / 3
        c1_y = sum(v.y for v in verts1) / 3
        c2_x = sum(v.x for v in verts2) / 3
        c2_y = sum(v.y for v in verts2) / 3

        if (c1_x - c2_x) * nx + (c1_y - c2_y) * ny < 0:
            nx, ny = -nx, -ny

        self._applyImpulse(tri1, tri2, nx, ny, min_overlap)

    def _get_polygon_axes(self, verts: list[Vector2Float]) -> list[tuple[float, float]]:
        axes = []
        for i in range(len(verts)):
            p1 = verts[i]
            p2 = verts[(i + 1) % len(verts)]
            edge_x = p2.x - p1.x
            edge_y = p2.y - p1.y
            length = sqrt(edge_x ** 2 + edge_y ** 2)
            if length > 0:
                axes.append((-edge_y / length, edge_x / length))
        return axes

    def _project_polygon(self, verts: list[Vector2Float], ax: float, ay: float) -> tuple[float, float]:
        projections = [v.x * ax + v.y * ay for v in verts]
        return min(projections), max(projections)
