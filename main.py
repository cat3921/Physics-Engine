from src.core import Ball, PhysicCore
from src.drawCore import PyGameDrawer
from src.assets import Vector2, Color, Vector2Float
import os

os.chdir(r"C:\Users\ivan0\OneDrive\Desktop\нужно\python_work\проэкты\физ. движок\src")

ball1 = Ball(Vector2Float(200,200),Vector2Float(2,2),20,Color(r=255,g=0,b=0))
ball2 = Ball(Vector2Float(400,400),Vector2Float(-2,-2),20,Color(r=0,g=255,b=0))

drawer = PyGameDrawer(Vector2(600,400),Color(r=50,g=50,b=75))
physickEngne = PhysicCore()

physickEngne.objects.append(ball1)
physickEngne.objects.append(ball2)

while True:
    physickEngne.update()
    drawer.update(physickEngne.objects)
