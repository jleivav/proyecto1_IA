"""Pruebas de reglas, búsqueda y partidas por consola de la Entrega 2.

Ejecutar con: python -B -m unittest -v test_ataxx
Solo utiliza la biblioteca estándar y no modifica archivos de la partida.
"""

import contextlib
import io
from math import inf
import os
from pathlib import Path
import random
import subprocess
import sys
import unittest
from unittest.mock import patch

import main


def minimax_sin_poda(tablero, jugador, agente, profundidad, historial,
                     pases=0):
    """Referencia exhaustiva para contrastar valores y nodos de Alfa-Beta."""
    a, b = main.contar_fichas(tablero)
    if a == 0 or b == 0 or a + b == len(tablero) ** 2 or pases == 2:
        diferencia = a - b if agente == "A" else b - a
        valor = 0 if diferencia == 0 else inf if diferencia > 0 else -inf
        return valor, 1

    if historial.count(main.obtener_estado(tablero, jugador)) >= 3:
        return 0, 1

    rival = main.cambiar_turno(jugador)
    jugadas = main.obtener_movimientos(tablero, jugador)
    if not jugadas:
        estado = main.obtener_estado(tablero, rival)
        valor, nodos = minimax_sin_poda(
            tablero, rival, agente, profundidad, historial + [estado],
            pases + 1
        )
        return valor, nodos + 1

    if profundidad == 0:
        return main.evaluar_heuristica(tablero, agente), 1

    valores = []
    nodos = 1
    for jugada in jugadas:
        siguiente = main.simular_jugada(tablero, jugada, jugador)
        estado = main.obtener_estado(siguiente, rival)
        valor, visitados = minimax_sin_poda(
            siguiente, rival, agente, profundidad - 1, historial + [estado]
        )
        valores.append(valor)
        nodos += visitados

    valor = max(valores) if jugador == agente else min(valores)
    return valor, nodos


def entradas_de_jugadas(jugadas):
    """Convierte jugadas desde índices 0 en entradas de consola desde 1."""
    return [str(valor + 1) for jugada in jugadas
            for coordenada in jugada for valor in coordenada]


def preparar_partida_agente(n, agente, profundidad):
    """Prepara entradas humanas legales para reproducir una partida entera."""
    entradas = [str(n), "2" if agente == "A" else "3", str(profundidad)]
    tablero = main.crear_tablero(n)
    jugador = "A"
    historial = [main.obtener_estado(tablero, jugador)]
    pases = 0
    turnos_agente = 0

    for _ in range(500):
        if main.evaluar_terminal(
            tablero, jugador, agente, historial, pases
        ) is not None:
            return entradas, tablero, turnos_agente, historial, jugador

        jugadas = main.obtener_movimientos(tablero, jugador)
        if jugadas:
            pases = 0
            if jugador == agente:
                jugada = main.mejor_movimiento(
                    tablero, agente, profundidad, historial
                )
                turnos_agente += 1
            else:
                # Humano guionado: prioriza clonaciones y luego fichas.
                def preferencia(jugada):
                    (f, c), (nf, nc) = jugada
                    clonacion = max(abs(f - nf), abs(c - nc)) == 1
                    siguiente = main.simular_jugada(tablero, jugada, jugador)
                    a, b = main.contar_fichas(siguiente)
                    return clonacion, a if jugador == "A" else b

                jugada = max(jugadas, key=preferencia)
                entradas.extend(entradas_de_jugadas([jugada]))

            if jugada not in jugadas:
                raise AssertionError("El agente eligió una jugada ilegal")
            main.aplicar_jugada(tablero, jugada, jugador)
        else:
            pases += 1

        jugador = main.cambiar_turno(jugador)
        historial.append(main.obtener_estado(tablero, jugador))

    raise AssertionError("La partida de prueba superó 500 turnos")


class PruebasAtaxx(unittest.TestCase):
    def ejecutar_consola(self, entradas):
        resultado = subprocess.run(
            [sys.executable, "-B", str(Path(main.__file__).resolve())],
            input="\n".join(entradas) + "\n", text=True,
            capture_output=True, timeout=60, encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"}
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        return resultado.stdout

    def evaluar(self, tablero, jugador, agente, profundidad, historial=None,
                pases=0, estadisticas=None):
        if historial is None:
            historial = [main.obtener_estado(tablero, jugador)]
        return main.minimax(
            tablero, jugador, agente, profundidad, -inf, inf, historial,
            pases, estadisticas
        )

    def test_configuracion_y_tamanos(self):
        for n in (5, 6, 7, 10):
            with self.subTest(n=n):
                tablero = main.crear_tablero(n)
                self.assertEqual(len(tablero), n)
                self.assertTrue(all(len(fila) == n for fila in tablero))
                self.assertEqual(main.contar_fichas(tablero), (2, 2))
                self.assertEqual(tablero[0][0], "A")
                self.assertEqual(tablero[-1][-1], "A")
                self.assertEqual(tablero[0][-1], "B")
                self.assertEqual(tablero[-1][0], "B")
                self.assertEqual(sum(f.count(".") for f in tablero), n*n-4)
                self.assertEqual(len({id(fila) for fila in tablero}), n)
        for n in (-10, 0, 1, 4):
            with self.assertRaises(ValueError):
                main.crear_tablero(n)

    def test_validacion_de_entradas(self):
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("builtins.input", side_effect=["a", "4", "5"]):
                self.assertEqual(main.pedir_tamano_tablero(), 5)
            with patch("builtins.input", side_effect=["0", "3.5", "-2", "3"]):
                self.assertEqual(main.pedir_profundidad(), 3)
            for modo, esperado in (("1", None), ("2", "A"), ("3", "B")):
                with patch("builtins.input", side_effect=["x", modo]):
                    self.assertEqual(main.pedir_jugador_agente(), esperado)
            with patch("builtins.input", side_effect=["0", "6", "2", "3"]):
                self.assertEqual(main.pedir_coordenadas(5), (1, 2))

    def test_generador_contra_definicion_de_distancia(self):
        azar = random.Random(1591)
        for n in (5, 7):
            for _ in range(8):
                tablero = [[azar.choice("AB...") for _ in range(n)]
                           for _ in range(n)]
                for jugador in ("A", "B"):
                    esperadas = {
                        ((f, c), (nf, nc))
                        for f in range(n) for c in range(n)
                        for nf in range(n) for nc in range(n)
                        if tablero[f][c] == jugador
                        and tablero[nf][nc] == "."
                        and max(abs(f-nf), abs(c-nc)) in (1, 2)
                    }
                    jugadas = main.obtener_movimientos(tablero, jugador)
                    self.assertEqual(set(jugadas), esperadas)
                    self.assertEqual(len(jugadas), len(esperadas))
                    self.assertEqual(
                        main.tiene_movimientos(tablero, jugador, n),
                        bool(esperadas)
                    )

    def test_clonacion_y_saltos_en_todas_las_direcciones(self):
        tablero = [["."] * 5 for _ in range(5)]
        tablero[2][2] = "A"
        for destino in main.Mov_val(tablero, 2, 2, 5):
            with self.subTest(destino=destino):
                copia = main.simular_jugada(tablero, ((2, 2), destino), "A")
                distancia = max(abs(destino[0]-2), abs(destino[1]-2))
                self.assertEqual(copia[destino[0]][destino[1]], "A")
                self.assertEqual(copia[2][2], "A" if distancia == 1 else ".")
                self.assertEqual(
                    main.contar_fichas(copia), (2 if distancia == 1 else 1, 0)
                )
        self.assertEqual(main.contar_fichas(tablero), (1, 0))

    def test_salto_y_conversion_de_ocho_vecinos(self):
        tablero = [["."] * 5 for _ in range(5)]
        tablero[0][0] = "A"
        tablero[4][4] = "B"
        vecinos = [(f, c) for f in range(1, 4) for c in range(1, 4)
                   if (f, c) != (2, 2)]
        for f, c in vecinos:
            tablero[f][c] = "B"
        jugada = ((0, 0), (2, 2))
        self.assertIn(jugada, main.obtener_movimientos(tablero, "A"))
        main.aplicar_jugada(tablero, jugada, "A")
        self.assertEqual(tablero[0][0], ".")
        self.assertTrue(all(tablero[f][c] == "A" for f, c in vecinos))
        self.assertEqual(main.contar_fichas(tablero), (9, 1))
        self.assertEqual(tablero[4][4], "B")

    def test_partida_del_anexo(self):
        tablero = main.crear_tablero(5)
        jugadas = [((4, 4), (2, 4)), ((4, 0), (2, 2)), ((2, 4), (1, 3))]
        for jugador, jugada in zip("ABA", jugadas):
            self.assertIn(jugada, main.obtener_movimientos(tablero, jugador))
            main.aplicar_jugada(tablero, jugada, jugador)
        self.assertEqual(main.contar_fichas(tablero), (5, 0))
        self.assertEqual(main.obtener_ganador(tablero), "A")
        self.assertTrue(main.jugador_sin_fichas(tablero, "B"))

    def test_busqueda_no_modifica_tablero_ni_historial(self):
        tablero = main.crear_tablero(5)
        estado = main.obtener_estado(tablero, "A")
        historial = [estado]
        copia_historial = historial.copy()
        main.mejor_movimiento(tablero, "A", 3, historial)
        self.assertEqual(main.obtener_estado(tablero, "A"), estado)
        self.assertEqual(historial, copia_historial)
        copia = main.simular_jugada(tablero, ((0, 0), (1, 1)), "A")
        self.assertTrue(all(a is not b for a, b in zip(copia, tablero)))

    def test_heuristica_y_perspectiva(self):
        tablero = main.crear_tablero(5)
        self.assertEqual(main.evaluar_heuristica(tablero, "A"), 0)
        main.aplicar_jugada(tablero, ((0, 0), (1, 1)), "A")
        movilidad_a = len(main.obtener_movimientos(tablero, "A"))
        movilidad_b = len(main.obtener_movimientos(tablero, "B"))
        esperado = 10 + movilidad_a - movilidad_b
        self.assertEqual(main.evaluar_heuristica(tablero, "A"), esperado)
        self.assertEqual(main.evaluar_heuristica(tablero, "B"), -esperado)

    def test_profundidad_cero_no_simula_jugadas(self):
        tablero = main.crear_tablero(5)
        with patch.object(main, "simular_jugada") as simular:
            self.assertEqual(self.evaluar(tablero, "A", "A", 0), 0)
            simular.assert_not_called()
        for invalida in (0, -1, 1.5, "2"):
            with self.assertRaises(ValueError):
                main.mejor_movimiento(tablero, "A", invalida)

    def test_valores_y_mejor_jugada_contra_minimax_sin_poda(self):
        tablero = main.crear_tablero(5)
        intermedio = main.simular_jugada(tablero, ((0, 0), (1, 1)), "A")
        casos = [(tablero, "A", 3), (intermedio, "B", 2),
                 (main.crear_tablero(7), "A", 2)]
        for posicion, jugador, profundidad in casos:
            historial = [main.obtener_estado(posicion, jugador)]
            for agente in ("A", "B"):
                with self.subTest(jugador=jugador, agente=agente,
                                  n=len(posicion), profundidad=profundidad):
                    esperado, nodos = minimax_sin_poda(
                        posicion, jugador, agente, profundidad, historial
                    )
                    estadisticas = {"nodos": 0, "podas": 0}
                    real = self.evaluar(
                        posicion, jugador, agente, profundidad, historial,
                        estadisticas=estadisticas
                    )
                    self.assertEqual(real, esperado)
                    self.assertLess(estadisticas["nodos"], nodos)
                    self.assertGreater(estadisticas["podas"], 0)

            jugada = main.mejor_movimiento(
                posicion, jugador, profundidad, historial
            )
            self.assertIn(jugada, main.obtener_movimientos(posicion, jugador))
            siguiente = main.simular_jugada(posicion, jugada, jugador)
            rival = main.cambiar_turno(jugador)
            estado = main.obtener_estado(siguiente, rival)
            valor_elegido, _ = minimax_sin_poda(
                siguiente, rival, jugador, profundidad - 1,
                historial + [estado]
            )
            optimo, _ = minimax_sin_poda(
                posicion, jugador, jugador, profundidad, historial
            )
            self.assertEqual(valor_elegido, optimo)

    def test_terminales_tienen_prioridad_sobre_heuristica(self):
        lleno_a = [["A"] * 5 for _ in range(5)]
        lleno_a[0][0] = "B"
        lleno_b = [["B"] * 5 for _ in range(5)]
        lleno_b[0][0] = "A"
        empate = [list("AAABBB") for _ in range(6)]
        sin_b = [["."] * 5 for _ in range(5)]
        sin_b[0][0] = "A"
        for tablero, esperado in ((lleno_a, inf), (lleno_b, -inf),
                                  (empate, 0), (sin_b, inf)):
            with self.subTest(esperado=esperado):
                with patch.object(main, "evaluar_heuristica") as heuristica:
                    self.assertEqual(self.evaluar(tablero, "A", "A", 0),
                                     esperado)
                    heuristica.assert_not_called()
                self.assertIsNone(main.mejor_movimiento(tablero, "A", 2))

    def test_agente_gana_y_elige_aun_con_derrota_forzada(self):
        victoria = [["."] * 5 for _ in range(5)]
        victoria[0][0] = "A"
        victoria[1][1] = "B"
        for agente in ("A", "B"):
            jugada = main.mejor_movimiento(victoria, agente, 2)
            siguiente = main.simular_jugada(victoria, jugada, agente)
            self.assertEqual(main.obtener_ganador(siguiente), agente)
            self.assertTrue(main.jugador_sin_fichas(
                siguiente, main.cambiar_turno(agente)
            ))
        derrota = [["B"] * 5 for _ in range(5)]
        derrota[0][0], derrota[0][1] = "A", "."
        self.assertEqual(self.evaluar(derrota, "A", "A", 1), -inf)
        self.assertEqual(main.mejor_movimiento(derrota, "A", 2),
                         ((0, 0), (0, 1)))

    def test_pase_obligatorio_dentro_de_busqueda(self):
        tablero = [["B"] * 5 for _ in range(5)]
        tablero[0][0], tablero[4][4] = "A", "."
        self.assertFalse(main.tiene_movimientos(tablero, "A", 5))
        self.assertTrue(main.tiene_movimientos(tablero, "B", 5))
        self.assertIsNone(main.mejor_movimiento(tablero, "A", 1))
        estadisticas = {"nodos": 0, "podas": 0}
        self.assertEqual(self.evaluar(tablero, "A", "A", 0,
                                     estadisticas=estadisticas),
                         main.evaluar_heuristica(tablero, "A"))
        self.assertEqual(estadisticas["nodos"], 2)
        # El pase de A no consume la jugada restante que permite a B ganar.
        self.assertEqual(self.evaluar(tablero, "A", "A", 1), -inf)
        self.assertEqual(self.evaluar(tablero, "A", "B", 1), inf)

    def test_dos_pases_en_busqueda_y_consola(self):
        # Sin obstáculos, ambos bloqueados con fichas implica tablero lleno.
        # Se fuerza la ausencia de jugadas para cubrir además la rama de pases.
        tablero = main.crear_tablero(5)
        tablero[1][1] = "A"
        estadisticas = {"nodos": 0, "podas": 0}
        with patch.object(main, "obtener_movimientos", return_value=[]):
            self.assertEqual(self.evaluar(tablero, "A", "A", 2,
                                         estadisticas=estadisticas), inf)
        self.assertEqual(estadisticas["nodos"], 3)
        salida = io.StringIO()
        with patch.object(main, "crear_tablero", return_value=tablero):
            with patch.object(main, "tiene_movimientos", return_value=False):
                with patch("builtins.input", side_effect=["5", "1"]):
                    with contextlib.redirect_stdout(salida):
                        main.juego_ataxx()
        self.assertEqual(salida.getvalue().count("Pasa su turno."), 2)
        self.assertIn("El ganador es A con 3 fichas", salida.getvalue())

    def test_repeticion_incluye_turno_y_afecta_la_busqueda(self):
        tablero = main.crear_tablero(5)
        estado_a = main.obtener_estado(tablero, "A")
        estado_b = main.obtener_estado(tablero, "B")
        historial = [estado_a, estado_b]
        self.assertFalse(main.hay_triple_repeticion(historial, estado_a))
        self.assertFalse(main.hay_triple_repeticion(historial, estado_b))
        self.assertTrue(main.hay_triple_repeticion(historial, estado_a))
        self.assertEqual(self.evaluar(tablero, "A", "A", 3, historial), 0)
        self.assertIsNone(main.mejor_movimiento(tablero, "A", 2, historial))

        preferida = main.mejor_movimiento(tablero, "A", 1)
        siguiente = main.simular_jugada(tablero, preferida, "A")
        repetido = main.obtener_estado(siguiente, "B")
        historial = [repetido, repetido, estado_a]
        self.assertEqual(self.evaluar(siguiente, "B", "A", 0,
                                     historial + [repetido]), 0)
        alternativa = main.mejor_movimiento(tablero, "A", 1, historial)
        self.assertNotEqual(alternativa, preferida)
        self.assertEqual(historial, [repetido, repetido, estado_a])

    def test_pase_produce_triple_repeticion(self):
        tablero = [["B"] * 5 for _ in range(5)]
        tablero[0][0], tablero[4][4] = "A", "."
        estado_a = main.obtener_estado(tablero, "A")
        estado_b = main.obtener_estado(tablero, "B")
        historial = [estado_b, estado_b, estado_a]
        self.assertEqual(self.evaluar(tablero, "A", "A", 0, historial), 0)

    def test_consola_humanos_anexo_y_entradas_invalidas(self):
        entradas = ["texto", "4", "-1", "5", "incorrecto", "1"]
        # Origen rival; luego origen propio y destino ocupado antes del válido.
        entradas += ["1", "5", "5", "5", "1", "1", "3", "5"]
        entradas += entradas_de_jugadas(
            [((4, 0), (2, 2)), ((2, 4), (1, 3))]
        )
        salida = self.ejecutar_consola(entradas)
        for mensaje in ("Ingrese un numero entero", "N es menor que 5",
                        "Modo no válido", "Debes seleccionar una ficha propia",
                        "Destino no válido", "El ganador es A con 5 fichas"):
            self.assertIn(mensaje, salida)
        self.assertNotIn("El agente está calculando", salida)

    def test_consola_triple_repeticion_real(self):
        ciclo = [((0, 0), (0, 2)), ((4, 0), (2, 0)),
                 ((0, 2), (0, 0)), ((2, 0), (4, 0))]
        entradas = ["5", "1"] + entradas_de_jugadas(ciclo * 2)
        salida = self.ejecutar_consola(entradas)
        self.assertIn("Empate por triple repetición", salida)
        self.assertEqual(salida.count("Turno del jugador"), 8)
        # La repetición también empata con cantidades distintas de fichas.
        tablero = main.crear_tablero(5)
        tablero[4][3] = "A"
        salida = io.StringIO()
        with patch.object(main, "crear_tablero", return_value=tablero):
            with patch("builtins.input", side_effect=entradas):
                with contextlib.redirect_stdout(salida):
                    main.juego_ataxx()
        self.assertIn("Empate por triple repetición", salida.getvalue())
        self.assertNotIn("El ganador", salida.getvalue())

    def test_consola_pase_y_tablero_lleno(self):
        tablero = [["B"] * 5 for _ in range(5)]
        tablero[0][0], tablero[4][4] = "A", "."
        salida = io.StringIO()
        with patch.object(main, "crear_tablero", return_value=tablero):
            with patch("builtins.input", side_effect=["5", "3", "1"]):
                with contextlib.redirect_stdout(salida):
                    main.juego_ataxx()
        self.assertEqual(salida.getvalue().count("Pasa su turno."), 1)
        self.assertIn("El agente B mueve", salida.getvalue())
        self.assertIn("El ganador es B con 24 fichas", salida.getvalue())
        self.assertTrue(main.tablero_lleno(tablero))

    def test_partidas_completas_con_agente_a_y_b(self):
        for n, agente in ((5, "A"), (5, "B"), (7, "A")):
            with self.subTest(n=n, agente=agente):
                entradas, tablero, turnos, historial, jugador = (
                    preparar_partida_agente(n, agente, 2)
                )
                salida = self.ejecutar_consola(entradas)
                self.assertGreater(turnos, 0)
                self.assertEqual(salida.count(f"El agente {agente} mueve"),
                                 turnos)
                self.assertIn("Cortes Alfa-Beta:", salida)
                estado = main.obtener_estado(tablero, jugador)
                if historial.count(estado) >= 3:
                    self.assertIn("Empate por triple repetición", salida)
                else:
                    resultado = io.StringIO()
                    with contextlib.redirect_stdout(resultado):
                        main.mostrar_resultado(tablero)
                    self.assertIn(resultado.getvalue().strip(), salida)


if __name__ == "__main__":
    unittest.main()
