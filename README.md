# Ataxx

Juego de estrategia por turnos en consola, desarrollado en equipo para Fundamentos de Inteligencia Artificial. Incluye un agente que usa minimax con poda alfa-beta.

## Tecnologías

Python 3 y su biblioteca estándar (`math`, `unittest`). No requiere instalar dependencias externas.

## Funcionalidades

- Tablero configurable de al menos 5 × 5.
- Modos: dos personas, agente como jugador A o agente como jugador B.
- Profundidad de búsqueda configurable: se recomienda empezar con 2.
- La heurística combina la diferencia de fichas y la movilidad.

## Inicio rápido

Desde la raíz del repositorio:

```bash
python main.py
```

Elige el tamaño del tablero y el modo de juego. Si juegas contra el agente, la consola también solicita la profundidad de búsqueda. Para mover una ficha, ingresa las coordenadas de origen y destino cuando el programa las pida.

## Estructura del proyecto

| Archivo | Contenido |
| --- | --- |
| [`main.py`](main.py) | Reglas, partida por consola y agente. |
| [`test_ataxx.py`](test_ataxx.py) | Pruebas de reglas, partidas y búsqueda. |

## Pruebas y comprobaciones

```bash
python -B -m unittest -v test_ataxx
```

La suite compara el agente alfa-beta con una implementación de referencia de minimax sin poda, además de comprobar reglas y partidas por consola.
