"""
color_engine.py
================
Motor de color de "The Color and The Choose".

Idea central
------------
La distancia entre dos colores en RGB NO corresponde a qué tan distintos
los percibe el ojo humano. Para medir similitud *perceptual* usamos el
espacio CIELAB y la métrica Delta E (ΔE).

- Convertimos el color objetivo de RGB -> Lab.
- Generamos tonos distractores tomando puntos dentro de un radio ΔE
  alrededor del objetivo (concepto similar a una "bola cerrada" dentro del calculo integral).
- Convertimos de vuelta a RGB para pintar.

Radio ΔE pequeño  -> colores muy parecidos -> nivel más difícil.
Radio ΔE grande   -> colores más distintos -> nivel más fácil.

Este módulo NO depende de pygame ni sabe nada del juego: solo de color.
"""

import math
import random


# ---------------------------------------------------------------------------
# 1. Conversión RGB <-> Lab
#    Pasamos por un paso intermedio (XYZ) como exige la definición de CIELAB.
#    Usamos el iluminante de referencia D65 (luz de día estándar).
# ---------------------------------------------------------------------------

# Punto blanco de referencia D65 (lo que el ojo toma como "blanco neutro").
_WHITE_X, _WHITE_Y, _WHITE_Z = 95.047, 100.000, 108.883


def _srgb_to_linear(channel):
    """Quita la corrección gamma de sRGB para un canal en rango 0..1."""
    if channel <= 0.04045:
        return channel / 12.92
    return ((channel + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(channel):
    """Vuelve a aplicar la corrección gamma de sRGB para un canal 0..1."""
    if channel <= 0.0031308:
        return channel * 12.92
    return 1.055 * (channel ** (1 / 2.4)) - 0.055


def rgb_to_lab(rgb):
    """Convierte un color RGB (0..255 cada canal) a coordenadas Lab.

    Devuelve una tupla (L, a, b):
      L = luminosidad   (0 = negro, 100 = blanco)
      a = eje verde(-)  a rojo(+)
      b = eje azul(-)   a amarillo(+)
    """
    r, g, b = [_srgb_to_linear(c / 255.0) for c in rgb]

    # RGB lineal -> XYZ (matriz estándar sRGB/D65), escalado a 0..100.
    x = (r * 0.4124 + g * 0.3576 + b * 0.1805) * 100
    y = (r * 0.2126 + g * 0.7152 + b * 0.0722) * 100
    z = (r * 0.0193 + g * 0.1192 + b * 0.9505) * 100

    # Normalizamos respecto al blanco de referencia.
    x, y, z = x / _WHITE_X, y / _WHITE_Y, z / _WHITE_Z

    def f(t):
        # Función no lineal de CIELAB que aproxima la respuesta del ojo.
        if t > 0.008856:
            return t ** (1 / 3)
        return 7.787 * t + 16 / 116

    fx, fy, fz = f(x), f(y), f(z)

    L = 116 * fy - 16
    a = 500 * (fx - fy)
    b_ = 200 * (fy - fz)
    return (L, a, b_)


def lab_to_rgb(lab):
    """Convierte coordenadas Lab de vuelta a RGB (0..255), recortando al rango."""
    L, a, b_ = lab

    fy = (L + 16) / 116
    fx = fy + a / 500
    fz = fy - b_ / 200

    def f_inv(t):
        if t ** 3 > 0.008856:
            return t ** 3
        return (t - 16 / 116) / 7.787

    x = f_inv(fx) * _WHITE_X
    y = f_inv(fy) * _WHITE_Y
    z = f_inv(fz) * _WHITE_Z
    x, y, z = x / 100, y / 100, z / 100

    # XYZ -> RGB lineal (matriz inversa).
    r = x * 3.2406 + y * -1.5372 + z * -0.4986
    g = x * -0.9689 + y * 1.8758 + z * 0.0415
    b = x * 0.0557 + y * -0.2040 + z * 1.0570

    rgb = []
    for c in (r, g, b):
        c = _linear_to_srgb(c)
        c = max(0, min(1, c))          # recortamos a 0..1 por seguridad
        rgb.append(round(c * 255))
    return tuple(rgb)


# ---------------------------------------------------------------------------
# 2. Delta E: qué tan distintos VE el ojo dos colores.
#    Usamos la fórmula CIE76 (distancia euclídea en Lab): simple y suficiente
#    para nuestro propósito de juego.
# ---------------------------------------------------------------------------

def delta_e(lab1, lab2):
    """Diferencia perceptual entre dos colores Lab.

    Guía de interpretación:
      < 1   imperceptible
      1-2   apenas visible de cerca
      2-10  claramente perceptible (rango ideal del juego)
      > 50  colores muy distintos
    """
    return math.sqrt(sum((c1 - c2) ** 2 for c1, c2 in zip(lab1, lab2)))


# ---------------------------------------------------------------------------
# 3. Generación de distractores dentro de un radio ΔE (la "bola cerrada").
# ---------------------------------------------------------------------------

def generate_similar_colors(base_rgb, count, radius, min_separation=2.0,
                            max_attempts=2000):
    """Genera `count` colores perceptualmente cercanos a `base_rgb`.

    Parámetros
    ----------
    base_rgb : tupla (r, g, b) del color objetivo.
    count    : cuántos distractores generar (las otras cuadrículas).
    radius   : radio máximo en ΔE. Más pequeño = más difícil.
    min_separation : ΔE mínimo entre los propios distractores, para que no
                     salgan dos casi idénticos y se vea variado.
    max_attempts   : tope de intentos para no quedar en bucle infinito.

    Devuelve una lista de tuplas RGB. Ninguna es igual al color base.
    """
    base_lab = rgb_to_lab(base_rgb)
    chosen_labs = []
    results = []
    attempts = 0

    while len(results) < count and attempts < max_attempts:
        attempts += 1

        # Punto aleatorio dentro de la esfera de radio `radius` en Lab.
        r = radius * (random.random() ** (1 / 3))   # distribución uniforme en volumen
        theta = random.uniform(0, math.pi)
        phi = random.uniform(0, 2 * math.pi)
        dL = r * math.cos(theta)
        da = r * math.sin(theta) * math.cos(phi)
        db = r * math.sin(theta) * math.sin(phi)

        cand_lab = (base_lab[0] + dL, base_lab[1] + da, base_lab[2] + db)
        cand_rgb = lab_to_rgb(cand_lab)

        # Volvemos a Lab desde el RGB recortado: así medimos el color REAL
        # que se va a pintar (el recorte pudo haberlo movido un poco).
        actual_lab = rgb_to_lab(cand_rgb)

        # Debe estar dentro del radio respecto al objetivo...
        if delta_e(actual_lab, base_lab) > radius:
            continue
        # ...no ser básicamente el mismo color objetivo...
        if delta_e(actual_lab, base_lab) < min_separation:
            continue
        # ...y estar separado de los otros distractores ya elegidos.
        if any(delta_e(actual_lab, c) < min_separation for c in chosen_labs):
            continue

        chosen_labs.append(actual_lab)
        results.append(cand_rgb)

    return results


def build_level_palette(base_rgb, total_cells, radius):
    """Arma la paleta completa de una cuadrícula de un nivel.

    Devuelve (palette, target_index):
      palette      : lista de RGB de longitud `total_cells`, ya mezclada.
                     Una de ellas es EXACTAMENTE el color objetivo.
      target_index : posición del color objetivo dentro de la paleta.
    """
    distractors = generate_similar_colors(base_rgb, total_cells - 1, radius)

    # Si por dificultad no logró generar suficientes, ampliamos el radio.
    grow = radius
    while len(distractors) < total_cells - 1:
        grow *= 1.5
        distractors = generate_similar_colors(base_rgb, total_cells - 1, grow)

    palette = distractors + [tuple(base_rgb)]
    random.shuffle(palette)
    target_index = palette.index(tuple(base_rgb))
    return palette, target_index


if __name__ == "__main__":
    # Prueba rápida por consola (sin pygame).
    amarillo = (255, 221, 0)
    lab = rgb_to_lab(amarillo)
    print("Amarillo RGB", amarillo, "-> Lab", tuple(round(x, 1) for x in lab))
    print("De vuelta a RGB:", lab_to_rgb(lab))
    palette, idx = build_level_palette(amarillo, 9, radius=12)
    print(f"\nPaleta 3x3 (objetivo en índice {idx}):")
    for i, c in enumerate(palette):
        mark = "  <-- OBJETIVO" if i == idx else ""
        print(f"  celda {i}: {c}{mark}")
