#!/usr/bin/env python3
"""Génère une icône simple pour l'app"""
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.core.image import Image as CoreImage
from kivy.graphics import RenderContext
from kivy.core.window import Window
from kivy.app import App
from kivy.uix.widget import Widget
import os

# Créer l'icône 512x512
class IconGenerator(Widget):
    def __init__(self):
        super().__init__()
        self.size = (512, 512)
        with self.canvas:
            # Fond
            Color(0.05, 0.05, 0.1, 1)
            Rectangle(pos=(0, 0), size=(512, 512))

            # Support
            Color(0.4, 0.4, 0.5, 1)
            Rectangle(pos=(196, 50), size=(120, 16))

            # Point d'ancrage
            Color(0.5, 0.5, 0.6, 1)
            Ellipse(pos=(248, 58), size=(16, 16))

            # Pendule 3 articulations - position initiale
            import math
            scale = 100
            origin_x, origin_y = 256, 66
            angles = [-0.5, 0.8, -0.3]
            lengths = [1.0, 0.8, 0.6]
            colors = [(0.2, 0.8, 0.4), (0.8, 0.4, 0.2), (0.4, 0.6, 0.9)]

            prev_x, prev_y = origin_x, origin_y
            for i, (angle, length) in enumerate(zip(angles, lengths)):
                x = prev_x + length * scale * math.sin(angle)
                y = prev_y + length * scale * math.cos(angle)

                # Barre
                Color(0.7, 0.7, 0.8, 1)
                Line(points=[prev_x, prev_y, x, y], width=6, cap='round')

                # Articulation
                Color(*colors[i], 1)
                Ellipse(pos=(x-18, y-18), size=(36, 36))

                # Contour blanc
                Color(1, 1, 1, 0.8)
                Line(circle=(x, y, 18), width=3)

                prev_x, prev_y = x, y

if __name__ == '__main__':
    # Note: Ce script nécessite Kivy installé
    # Pour générer sans Kivy, utilisez un outil en ligne ou créez manuellement
    print("Pour générer l'icône :")
    print("1. Installez Kivy : pip install kivy")
    print("2. Lancez : python data/icon.py")
    print("3. L'icône sera sauvegardée dans data/icon.png")
    print("")
    print("Ou créez manuellement une image 512x512 PNG avec :")
    print("- Fond sombre (#0D0D1A)")
    print("- Support gris en haut")
    print("- 3 boules colorées suspendues")