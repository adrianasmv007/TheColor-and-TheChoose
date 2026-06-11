"""
config.py
=========
Centro de control de "The Color and The Choose".

Aquí vive TODO lo que se puede ajustar sin tocar la lógica del juego:
colores base, número de niveles, cuadrículas por nivel, tiempos, radios
de dificultad y medidas de la ventana. De ser necesario cambiar el balance
del juego, esta es la pestaña que se debe editar.
"""

# ---------------------------------------------------------------------------
# Ventana
# ---------------------------------------------------------------------------
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 800
FPS = 60
TITLE = "The Color and The Choose"

# Colores RGB de interfaz (no son colores del juego, solo de la UI).
BG_COLOR = (18, 18, 22)
TEXT_COLOR = (240, 240, 240)
TEXT_DIM = (160, 160, 170)
ACCENT = (120, 200, 255)
GOOD = (90, 210, 120)
BAD = (235, 90, 90)


# ---------------------------------------------------------------------------
# Colores base del juego
# Cada partida arranca eligiendo UNO de estos como color objetivo.
# El RGB es un tono "representativo"; el motor genera los parecidos.
# ---------------------------------------------------------------------------
BASE_COLORS = {
    "Amarillo": (255, 221, 0),
    "Azul":     (0, 90, 220),
    "Morado":   (130, 30, 160),
    "Verde":    (30, 160, 60),
    "Cafe":     (120, 72, 40),
    "Rojo":     (220, 30, 30),
    "Rosado":   (245, 130, 175),
    "Blanco":   (245, 245, 245),
    "Negro":    (25, 25, 25),
    "Naranja":  (240, 130, 20),
}


# ---------------------------------------------------------------------------
# Niveles
# Cada nivel define: cuadrícula (filas x columnas), tiempo límite (segundos)
# y radio ΔE de dificultad (más pequeño = colores, más parecidos = más difícil).
#
# Recordatorio del diseño:
#   Nivel 1 -> 3x3 = 9 celdas,  7 s
#   Nivel 2 -> 4x4 = 16 celdas, 14 s
#   Nivel 3 -> 5x5 = 25 celdas, 20 s
# ---------------------------------------------------------------------------
LEVELS = [
    {"name": "Nivel 1", "grid": (3, 3), "time": 7,  "radius": 55},
    {"name": "Nivel 2", "grid": (4, 4), "time": 14, "radius": 30},
    {"name": "Nivel 3", "grid": (5, 5), "time": 20, "radius": 15},
]

# Blanco y negro viven en los extremos de luminosidad: sus variaciones se
# perciben distinto. Para esos colores usamos un radio un poco mayor para
# que el reto sea comparable al de los colores saturados.
RADIUS_BOOST = {
    "Blanco": 1.6,
    "Negro": 1.6,
}


# ---------------------------------------------------------------------------
# Tiempos de las pantallas (en segundos)
# ---------------------------------------------------------------------------
WELCOME_DURATION = 6.0      # animación de bienvenida que muestra el objetivo
MEMORIZE_DURATION = 2.5     # vistazo al color objetivo al empezar cada nivel
RESULT_DURATION = 2.5       # pantalla de "correcto / incorrecto"


# ---------------------------------------------------------------------------
# Cuadrícula (dibujo)
# ---------------------------------------------------------------------------
GRID_MARGIN = 60            # margen alrededor de la cuadrícula
CELL_GAP = 8                # separación entre celdas
CURSOR_WIDTH = 5            # grosor del marco del cursor (Karel)
CURSOR_COLOR = (255, 255, 255)
CURSOR_SHADOW = (0, 0, 0)


def radius_for(color_name, level_index):
    """Devuelve el radio ΔE final para un color y nivel dados.

    Aplica el ajuste de RADIUS_BOOST si el color lo necesita
    (blanco / negro). Centraliza el cálculo para que game.py no
    tenga que conocer estos detalles.
    """
    base = LEVELS[level_index]["radius"]
    boost = RADIUS_BOOST.get(color_name, 1.0)
    return base * boost
