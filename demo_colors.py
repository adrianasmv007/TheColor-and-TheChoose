"""
tests/demo_colors.py
====================
Validación VISUAL del motor de color, sin necesidad de correr el juego.

Genera una imagen PNG donde, para cada color base del juego, se muestra
una fila de muestras: el color objetivo (marcado con un borde) rodeado de
distractores generados a un radio ΔE dado. Hay un bloque por cada nivel
de dificultad (fácil / medio / difícil) para comparar.

Sirve para que decidas si los radios elegidos "se ven bien al ojo".
Se puede correr en cualquier máquina con pygame instalado.
"""

import os
import sys

# Permite importar color_engine desde la carpeta superior.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
from color_engine import build_level_palette


# Los 10 colores base del juego (nombre + RGB representativo).
BASE_COLORS = [
    ("Amarillo", (255, 221, 0)),
    ("Azul",     (0, 90, 220)),
    ("Morado",   (130, 30, 160)),
    ("Verde",    (30, 160, 60)),
    ("Cafe",     (120, 72, 40)),
    ("Rojo",     (220, 30, 30)),
    ("Rosado",   (245, 130, 175)),
    ("Blanco",   (245, 245, 245)),
    ("Negro",    (25, 25, 25)),
    ("Naranja",  (240, 130, 20)),
]

# Tres dificultades para comparar el efecto del radio ΔE.
DIFFICULTIES = [
    ("Facil  (radio 60)", 55),
    ("Medio  (radio 45)", 30),
    ("Dificil(radio 30)", 15),
]

CELLS = 9          # muestras por fila (como el nivel 1)
SWATCH = 46        # tamaño de cada muestra en píxeles
PAD = 6
LABEL_W = 130      # ancho reservado para el nombre del color


def render():
    pygame.init()
    font = pygame.font.SysFont("Arial", 16)
    title_font = pygame.font.SysFont("Arial", 22, bold=True)

    row_h = SWATCH + PAD
    block_h = len(BASE_COLORS) * row_h + 50
    width = LABEL_W + CELLS * (SWATCH + PAD) + 40
    height = len(DIFFICULTIES) * block_h + 40

    surface = pygame.Surface((width, height))
    surface.fill((255, 255, 255))

    y = 20
    for diff_name, radius in DIFFICULTIES:
        surface.blit(title_font.render(diff_name, True, (0, 0, 0)), (20, y))
        y += 34
        for name, rgb in BASE_COLORS:
            surface.blit(font.render(name, True, (60, 60, 60)), (20, y + 12))
            palette, target_idx = build_level_palette(rgb, CELLS, radius)
            x = LABEL_W
            for i, color in enumerate(palette):
                rect = pygame.Rect(x, y, SWATCH, SWATCH)
                pygame.draw.rect(surface, color, rect)
                if i == target_idx:
                    # Marco para identificar el color objetivo.
                    pygame.draw.rect(surface, (0, 0, 0), rect, 3)
                    pygame.draw.rect(surface, (255, 255, 255), rect.inflate(-6, -6), 1)
                x += SWATCH + PAD
            y += row_h
        y += 16

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo_output.png")
    pygame.image.save(surface, out)
    pygame.quit()
    print("Imagen guardada en:", out)
    return out


if __name__ == "__main__":
    render()
