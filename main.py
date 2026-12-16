from src.core import Ball, PhysicCore, Tringle
from src.drawCore import PyGameDrawer
from src.assets import Vector2, Color, Vector2Float

ball1 = Ball(Vector2Float(200,200),Vector2Float(2,2),20,Color(r=255,g=0,b=0))
ball2 = Ball(Vector2Float(200,400),Vector2Float(2,-2),20,Color(r=0,g=255,b=0))
tring1 = Tringle(Vector2Float(300,300),Vector2Float(0,0),(Vector2Float(20,20),Vector2Float(-20,20),Vector2Float(20,-20)),Color(r=200,g=200,b=0))

drawer = PyGameDrawer(Vector2(600,400),Color(r=50,g=50,b=75))
physickEngne = PhysicCore()

physickEngne.objects.append(ball1)
physickEngne.objects.append(ball2)
physickEngne.objects.append(tring1)

while True:
    physickEngne.update()
    drawer.update(physickEngne.objects)
