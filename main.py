"""
main.py
=======
Punto de entrada de "The Color and The Choose".

Ejecuta:   python main.py

Aquí se arma el bucle principal del juego: inicia pygame, traduce las
teclas que pulsa el jugador en acciones del Game, deja que el Game avance
con el tiempo, y le pide al Renderer que dibuje el estado actual.
"""

import sys

import pygame

import config
import game as G
from game import Game
from ui import Renderer


def main():
    pygame.init()
    pygame.display.set_caption(config.TITLE)
    screen = pygame.display.set_mode((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    renderer = Renderer(screen)

    game = Game()
    running = True

    while running:
        # --- Eventos (teclado / cerrar ventana) -------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                if game.state == G.PLAYING:
                    if event.key == pygame.K_UP:
                        game.move_cursor(-1, 0)
                    elif event.key == pygame.K_DOWN:
                        game.move_cursor(1, 0)
                    elif event.key == pygame.K_LEFT:
                        game.move_cursor(0, -1)
                    elif event.key == pygame.K_RIGHT:
                        game.move_cursor(0, 1)
                    # Confirmar elección.
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        game.confirm_choice()

                elif game.state == G.GAME_OVER:
                    # Reiniciar la partida.
                    if event.key == pygame.K_RETURN:
                        game = Game()

        # --- Lógica -----------------------------------------------------
        game.update()

        # --- Dibujo -----------------------------------------------------
        renderer.draw(game)
        pygame.display.flip()
        clock.tick(config.FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
