"""
ui.py
=====
Capa visual de "The Color and The Choose".

Toma un objeto Game (que tiene el estado) y lo dibuja en la pantalla de
pygame. No decide NADA del juego: solo pinta lo que el estado dice.
Esto mantiene la lógica (game.py) y el dibujo (ui.py) separados.
"""

import math

import pygame

import config
import game as G


def _contrast_color(rgb):
    """Devuelve negro o blanco, el que mejor contraste con el fondo dado.

    Usa la luminancia percibida para decidir (texto legible sobre cualquier
    color de celda).
    """
    r, g, b = rgb
    luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return (0, 0, 0) if luminance > 140 else (255, 255, 255)


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.font_big = pygame.font.SysFont("Arial", 54, bold=True)
        self.font_mid = pygame.font.SysFont("Arial", 30, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 20)
        self.font_tiny = pygame.font.SysFont("Arial", 16)

    # ---- Utilidades de texto -------------------------------------------

    def _text(self, text, font, color, center):
        surf = font.render(text, True, color)
        rect = surf.get_rect(center=center)
        self.screen.blit(surf, rect)
        return rect

    # ---- Dispatcher principal ------------------------------------------

    def draw(self, game):
        self.screen.fill(config.BG_COLOR)
        if game.state == G.WELCOME:
            self._draw_welcome(game)
        elif game.state == G.MEMORIZE:
            self._draw_memorize(game)
        elif game.state == G.PLAYING:
            self._draw_playing(game)
        elif game.state == G.RESULT:
            self._draw_result(game)
        elif game.state == G.GAME_OVER:
            self._draw_game_over(game)

    # ---- Pantalla 1: bienvenida ----------------------------------------

    def _draw_welcome(self, game):
        cx = config.WINDOW_WIDTH // 2
        t = game.state_elapsed()

        self._text("The Color and The Choose", self.font_mid,
                   config.ACCENT, (cx, 90))
        self._text("Memoriza este color", self.font_small,
                   config.TEXT_DIM, (cx, 150))

        # Muestra grande del color objetivo, con un latido suave (animación).
        pulse = 1.0 + 0.05 * math.sin(t * 4)
        size = int(220 * pulse)
        rect = pygame.Rect(0, 0, size, size)
        rect.center = (cx, 380)
        pygame.draw.rect(self.screen, game.target_rgb, rect, border_radius=20)
        pygame.draw.rect(self.screen, config.TEXT_COLOR, rect, 3, border_radius=20)

        self._text(game.target_name.upper(), self.font_big,
                   config.TEXT_COLOR, (cx, 560))

        # Barra de cuenta regresiva de la bienvenida.
        remaining = max(0, config.WELCOME_DURATION - t)
        self._text(f"Empieza en {remaining:0.0f}...", self.font_small,
                   config.TEXT_DIM, (cx, 660))

    # ---- Pantalla 2a: memorizar (vistazo por nivel) --------------------

    def _draw_memorize(self, game):
        cx = config.WINDOW_WIDTH // 2
        self._text(game.current_level()["name"], self.font_mid,
                   config.ACCENT, (cx, 120))
        self._text("Recuerda el color objetivo", self.font_small,
                   config.TEXT_DIM, (cx, 175))

        rect = pygame.Rect(0, 0, 240, 240)
        rect.center = (cx, 400)
        pygame.draw.rect(self.screen, game.target_rgb, rect, border_radius=20)
        pygame.draw.rect(self.screen, config.TEXT_COLOR, rect, 3, border_radius=20)

        self._text(game.target_name.upper(), self.font_mid,
                   config.TEXT_COLOR, (cx, 580))

    # ---- Geometría de la cuadrícula ------------------------------------

    def _grid_geometry(self, game):
        """Calcula tamaño y origen de las celdas para centrar la cuadrícula."""
        margin = config.GRID_MARGIN
        gap = config.CELL_GAP
        avail_w = config.WINDOW_WIDTH - 2 * margin
        avail_h = config.WINDOW_HEIGHT - 2 * margin - 80  # espacio para HUD

        cell = min(
            (avail_w - (game.cols - 1) * gap) // game.cols,
            (avail_h - (game.rows - 1) * gap) // game.rows,
        )
        grid_w = game.cols * cell + (game.cols - 1) * gap
        grid_h = game.rows * cell + (game.rows - 1) * gap
        origin_x = (config.WINDOW_WIDTH - grid_w) // 2
        origin_y = (config.WINDOW_HEIGHT - grid_h) // 2 + 30
        return cell, gap, origin_x, origin_y

    # ---- Pantalla 2b: jugando ------------------------------------------

    def _draw_playing(self, game):
        cell, gap, ox, oy = self._grid_geometry(game)

        # HUD superior: nivel, tiempo y puntaje.
        self._text(game.current_level()["name"], self.font_small,
                   config.TEXT_DIM, (90, 35))
        self._text(f"Puntaje: {game.score}", self.font_small,
                   config.TEXT_DIM, (config.WINDOW_WIDTH - 90, 35))

        # Cronómetro grande y centrado; rojo cuando queda poco.
        tleft = game.time_left()
        timer_color = config.BAD if tleft <= 3 else config.TEXT_COLOR
        self._text(f"{tleft:0.1f}s", self.font_mid, timer_color,
                   (config.WINDOW_WIDTH // 2, 35))

        # Celdas.
        for i, color in enumerate(game.palette):
            r = i // game.cols
            c = i % game.cols
            x = ox + c * (cell + gap)
            y = oy + r * (cell + gap)
            rect = pygame.Rect(x, y, cell, cell)
            pygame.draw.rect(self.screen, color, rect, border_radius=8)

        # Cuadro Seleccionador: cursor que resalta la celda seleccionada.
        kr, kc = game.cursor_row, game.cursor_col
        kx = ox + kc * (cell + gap)
        ky = oy + kr * (cell + gap)
        krect = pygame.Rect(kx, ky, cell, cell)
        # Sombra exterior + marco brillante = se ve sobre cualquier color.
        pygame.draw.rect(self.screen, config.CURSOR_SHADOW,
                         krect.inflate(8, 8), config.CURSOR_WIDTH + 4,
                         border_radius=12)
        pygame.draw.rect(self.screen, config.CURSOR_COLOR,
                         krect.inflate(4, 4), config.CURSOR_WIDTH,
                         border_radius=10)

        self._text("Flechas: mover    Enter/Espacio: elegir",
                   self.font_tiny, config.TEXT_DIM,
                   (config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT - 22))

    # ---- Pantalla 3: resultado -----------------------------------------

    def _draw_result(self, game):
        cx = config.WINDOW_WIDTH // 2
        if game.last_choice_correct:
            self._text("¡CORRECTO!", self.font_big, config.GOOD, (cx, 250))
            msg = "Avanzas al siguiente nivel" \
                if game.level_index < len(config.LEVELS) - 1 \
                else "¡Has completado el ultimo nivel!"
            self._text(msg, self.font_small, config.TEXT_DIM, (cx, 330))
        else:
            self._text("INCORRECTO", self.font_big, config.BAD, (cx, 250))
            self._text("Ese no era el color objetivo", self.font_small,
                       config.TEXT_DIM, (cx, 330))

        # Muestra cuál era el color correcto.
        self._text("El color era:", self.font_small, config.TEXT_DIM, (cx, 420))
        rect = pygame.Rect(0, 0, 130, 130)
        rect.center = (cx, 510)
        pygame.draw.rect(self.screen, game.target_rgb, rect, border_radius=14)
        pygame.draw.rect(self.screen, config.TEXT_COLOR, rect, 3, border_radius=14)
        self._text(game.target_name.upper(), self.font_small,
                   config.TEXT_COLOR, (cx, 600))

    # ---- Pantalla final: game over -------------------------------------

    def _draw_game_over(self, game):
        cx = config.WINDOW_WIDTH // 2
        if game.won:
            self._text("¡GANASTE!", self.font_big, config.GOOD, (cx, 250))
            self._text("Superaste los 3 niveles", self.font_mid,
                       config.TEXT_COLOR, (cx, 330))
        else:
            self._text("FIN DEL JUEGO", self.font_big, config.BAD, (cx, 250))
            self._text(f"Llegaste al {game.current_level()['name']}",
                       self.font_mid, config.TEXT_COLOR, (cx, 330))

        self._text(f"Puntaje final: {game.score} / {len(config.LEVELS)}",
                   self.font_small, config.TEXT_DIM, (cx, 420))
        self._text("Enter: jugar de nuevo      Esc: salir",
                   self.font_small, config.ACCENT, (cx, 520))
