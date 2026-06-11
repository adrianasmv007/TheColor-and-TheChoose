"""
game.py
=======
El cerebro de "The Color and The Choose".

Maneja TODO el estado del juego pero NO dibuja nada (de eso se encarga ui.py)
ni lee eventos de teclado directamente (eso lo traduce main.py). Así la
lógica queda limpia y se podría probar sin necesidad de tener que importar pygame.

Pantallas (estados):
    WELCOME   -> animación de bienvenida que presenta el color objetivo
    MEMORIZE  -> vistazo breve al objetivo al inicio de cada nivel
    PLAYING   -> la cuadrícula; el jugador se mueve dentro de las cuadriculas y elige
    RESULT    -> indica acierto / fallo
    GAME_OVER -> se acabó (ganó los 3 niveles o falló / se quedó sin tiempo)
"""

import random
import time

import config
from color_engine import build_level_palette


# Nombres de los estados (usar constantes evita errores de tipeo).
WELCOME = "WELCOME"
MEMORIZE = "MEMORIZE"
PLAYING = "PLAYING"
RESULT = "RESULT"
GAME_OVER = "GAME_OVER"


class Game:
    """Estado completo de una partida."""

    def __init__(self):
        # Elegimos el color objetivo de toda la partida, al azar.
        self.target_name = random.choice(list(config.BASE_COLORS.keys()))
        self.target_rgb = config.BASE_COLORS[self.target_name]

        self.level_index = 0          # 0,1,2  -> Nivel 1,2,3
        self.score = 0
        self.won = False              # True si completó los 3 niveles

        # Estado de la cuadrícula del nivel actual.
        self.palette = []             # lista de RGB
        self.target_index = 0         # posición del objetivo en la paleta
        self.rows = 0
        self.cols = 0
        self.cursor_row = 0
        self.cursor_col = 0

        # Cronómetros.
        self._state = WELCOME
        self._state_started = time.time()
        self._level_deadline = None   # momento límite para elegir (PLAYING)

        self.last_choice_correct = None  # para la pantalla de resultado

    # ---- Manejo de estado / tiempo -------------------------------------

    @property
    def state(self):
        return self._state

    def _enter(self, new_state):
        self._state = new_state
        self._state_started = time.time()

    def state_elapsed(self):
        """Segundos transcurridos en el estado actual."""
        return time.time() - self._state_started

    def time_left(self):
        """Segundos restantes para elegir en PLAYING (0 si no aplica)."""
        if self._level_deadline is None:
            return 0
        return max(0, self._level_deadline - time.time())

    # ---- Configuración de un nivel -------------------------------------

    def _setup_level(self):
        """Genera la cuadrícula y la paleta del nivel actual."""
        level = config.LEVELS[self.level_index]
        self.rows, self.cols = level["grid"]
        total = self.rows * self.cols

        radius = config.radius_for(self.target_name, self.level_index)
        self.palette, self.target_index = build_level_palette(
            self.target_rgb, total, radius
        )

        # Karel arranca en el centro de la cuadrícula.
        self.cursor_row = self.rows // 2
        self.cursor_col = self.cols // 2

    def current_level(self):
        return config.LEVELS[self.level_index]

    # ---- Transiciones entre pantallas ----------------------------------

    def update(self):
        """Avanza el juego según el tiempo. Se llama cada frame.

        Devuelve True mientras el juego sigue vivo, False si terminó
        (para que main.py sepa cuándo cerrar o reiniciar).
        """
        now_elapsed = self.state_elapsed()

        if self._state == WELCOME:
            if now_elapsed >= config.WELCOME_DURATION:
                self._setup_level()
                self._enter(MEMORIZE)

        elif self._state == MEMORIZE:
            if now_elapsed >= config.MEMORIZE_DURATION:
                self._enter(PLAYING)
                self._level_deadline = time.time() + self.current_level()["time"]

        elif self._state == PLAYING:
            if self.time_left() <= 0:
                # Se acabó el tiempo: cuenta como fallo.
                self.last_choice_correct = False
                self._enter(RESULT)

        elif self._state == RESULT:
            if now_elapsed >= config.RESULT_DURATION:
                if self.last_choice_correct:
                    # Avanza de nivel o gana el juego.
                    self.level_index += 1
                    if self.level_index >= len(config.LEVELS):
                        self.won = True
                        self._enter(GAME_OVER)
                    else:
                        self._setup_level()
                        self._enter(MEMORIZE)
                else:
                    # Falló: fin del juego.
                    self._enter(GAME_OVER)

        return self._state != GAME_OVER

    # ---- Acciones del jugador ------------------------------------------

    def move_cursor(self, d_row, d_col):
        """Para que pueda moverse dentro de los límites de la cuadrícula."""
        if self._state != PLAYING:
            return
        self.cursor_row = max(0, min(self.rows - 1, self.cursor_row + d_row))
        self.cursor_col = max(0, min(self.cols - 1, self.cursor_col + d_col))

    def cursor_index(self):
        """Índice lineal de la celda donde está la cuadricula selec."""
        return self.cursor_row * self.cols + self.cursor_col

    def confirm_choice(self):
        """El jugador confirma la celda actual (Enter o Espacio)."""
        if self._state != PLAYING:
            return
        chosen = self.cursor_index()
        self.last_choice_correct = (chosen == self.target_index)
        if self.last_choice_correct:
            self.score += 1
        self._enter(RESULT)
