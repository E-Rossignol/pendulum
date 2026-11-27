#!/usr/bin/env python3
"""Génère l'icône de l'app avec PIL (pas de Kivy requis)"""
from PIL import Image, ImageDraw
import math
import os

# Créer image 512x512
img = Image.new('RGBA', (512, 512), (13, 13, 26, 255))
draw = ImageDraw.Draw(img)

# Couleurs
DARK_BG = (13, 13, 26, 255)
SUPPORT_COLOR = (102, 102, 128, 255)
ANCHOR_COLOR = (128, 128, 153, 255)
ROD_COLOR = (179, 179, 204, 255)
JOINT_COLORS = [
    (51, 204, 102, 255),   # Vert
    (204, 102, 51, 255),   # Orange
    (102, 153, 230, 255),  # Bleu
]
WHITE = (255, 255, 255, 255)

# Support en haut
draw.rectangle([196, 40, 316, 56], fill=SUPPORT_COLOR)

# Point d'ancrage
draw.ellipse([240, 50, 272, 82], fill=ANCHOR_COLOR)

# Pendule 3 articulations
scale = 100
origin_x, origin_y = 256, 58
angles = [-0.6, 0.9, -0.4]
lengths = [1.0, 0.8, 0.6]

prev_x, prev_y = origin_x, origin_y
for i, (angle, length) in enumerate(zip(angles, lengths)):
    x = prev_x + length * scale * math.sin(angle)
    y = prev_y + length * scale * math.cos(angle)

    # Barre
    draw.line([(prev_x, prev_y), (x, y)], fill=ROD_COLOR, width=8, joint='curve')

    # Articulation
    r = 22
    draw.ellipse([x-r, y-r, x+r, y+r], fill=JOINT_COLORS[i])

    # Contour blanc
    draw.ellipse([x-r, y-r, x+r, y+r], outline=WHITE, width=4)

    prev_x, prev_y = x, y

# Sauvegarder
output_path = os.path.join(os.path.dirname(__file__), 'icon.png')
img.save(output_path)
print(f"Icône générée : {output_path}")

# Aussi générer le presplash (320x480 portrait)
presplash = Image.new('RGBA', (320, 480), (13, 13, 26, 255))
draw2 = ImageDraw.Draw(presplash)

# Titre
draw2.rectangle([60, 180, 260, 220], fill=(51, 153, 102, 255))
# Simulation simple : texte "PENDULE" - on fait un rectangle arrondi pour simuler
draw2.rounded_rectangle([60, 180, 260, 220], radius=20, fill=(51, 153, 102, 255))

presplash_path = os.path.join(os.path.dirname(__file__), 'presplash.png')
presplash.save(presplash_path)
print(f"Presplash généré : {presplash_path}")