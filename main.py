from math import inf


# La cantidad de fichas es el objetivo; la movilidad aporta alternativas.
PESO_FICHAS = 10
PESO_MOVILIDAD = 1


def crear_tablero(n):
    """Crea la configuración inicial de un tablero para Attax.

    Args:
        n (int): Tamaño del tablero. Debe ser mayor o igual a 5.

    Returns:
        list[list[str]]: Matriz de n x n con la configuración inicial.

    Raises:
        ValueError: Si n es menor que 5.
    """
    if n < 5:
        raise ValueError("El tamaño del tablero debe ser mayor o igual a 5")

    tablero = [["." for _ in range(n)] for _ in range(n)]

    tablero[0][0] = "A"
    tablero[n - 1][n - 1] = "A"
    tablero[0][n - 1] = "B"
    tablero[n - 1][0] = "B"

    return tablero


def contar_fichas(tablero):
    """Cuenta las fichas de ambos jugadores en el tablero.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.

    Returns:
        tuple[int, int]: Cantidad de fichas de A y B, respectivamente.
    """
    fichas_a = 0
    fichas_b = 0

    for fila in tablero:
        for casilla in fila:
            if casilla == "A":
                fichas_a += 1
            elif casilla == "B":
                fichas_b += 1

    return fichas_a, fichas_b


def tablero_lleno(tablero):
    """Comprueba si el tablero no contiene casillas vacías.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.

    Returns:
        bool: True si el tablero está lleno; False en caso contrario.
    """
    for fila in tablero:
        if "." in fila:
            return False

    return True


def jugador_sin_fichas(tablero, jugador):
    """Comprueba si un jugador se quedó sin fichas.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.
        jugador (str): Jugador que se desea comprobar.

    Returns:
        bool: True si el jugador no tiene fichas; False en caso contrario.

    Raises:
        ValueError: Si el jugador no es "A" ni "B".
    """
    fichas_a, fichas_b = contar_fichas(tablero)

    if jugador == "A":
        return fichas_a == 0
    if jugador == "B":
        return fichas_b == 0

    raise ValueError("El jugador debe ser 'A' o 'B'.")


def cambiar_turno(jugador):
    """Cambia el turno entre los jugadores A y B.

    Args:
        jugador (str): Jugador actual.

    Returns:
        str: Jugador al que corresponde el siguiente turno.

    Raises:
        ValueError: Si el jugador no es "A" ni "B".
    """
    if jugador == "A":
        return "B"
    if jugador == "B":
        return "A"

    raise ValueError("El jugador debe ser 'A' o 'B'.")


def obtener_ganador(tablero):
    """Obtiene al jugador con mayor cantidad de fichas.

    Args:
        tablero (list[list[str]]): Estado final del tablero.

    Returns:
        str | None: "A" o "B" si existe ganador; None si hay empate.
    """
    fichas_a, fichas_b = contar_fichas(tablero)

    if fichas_a > fichas_b:
        return "A"
    if fichas_a < fichas_b:
        return "B"

    return None


def obtener_estado(tablero, jugador):
    """Obtiene una representación inmutable del estado del juego.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.
        jugador (str): Jugador al que le corresponde el turno.

    Returns:
        tuple: Configuración del tablero y jugador en turno.

    Raises:
        ValueError: Si el jugador no es "A" ni "B".
    """
    if jugador not in ("A", "B"):
        raise ValueError("El jugador debe ser 'A' o 'B'.")

    tablero_estado = tuple(tuple(fila) for fila in tablero)
    return tablero_estado, jugador


def imprimir_tablero(tablero):
    """Imprime el tablero con números de filas y columnas alineados.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.

    Returns:
        None: La función únicamente imprime el tablero en pantalla.
    """
    n = len(tablero)
    ancho = len(str(n))

    print(" " * (ancho + 1), end="")

    for columna in range(1, n + 1):
        print(f"{columna:>{ancho}}", end=" ")

    print()

    for numero_fila, fila in enumerate(tablero, start=1):
        print(f"{numero_fila:>{ancho}}", end=" ")

        for casilla in fila:
            print(f"{casilla:>{ancho}}", end=" ")

        print()


def pedir_tamano_tablero():
    """Solicita y valida el tamaño del tablero de Attax.

    Returns:
        int: Tamaño válido del tablero, mayor o igual a 5.
    """
    while True:
        try:
            n = int(input("Ingrese tamaño del tablero: "))

            if n >= 5:
                return n

            print("N es menor que 5")

        except ValueError:
            print("Ingrese un numero entero")


def pedir_coordenadas(n):
    """Solicita y valida una coordenada de Attax.

    Args:
        n (int): Tamaño del tablero.

    Returns:
        tuple[int, int]: Fila y columna convertidas a índices desde 0.
    """
    while True:
        try:
            f = int(input("Ingrese fila: "))
            c = int(input("Ingrese columna: "))

            if 1 <= f <= n and 1 <= c <= n:
                return f - 1, c - 1

            print("Indices no validos")

        except ValueError:
            print("Ingrese un numero entero")


def pedir_jugada(n):
    """Solicita las coordenadas de origen y destino de una jugada.

    Args:
        n (int): Tamaño del tablero.

    Returns:
        tuple: Coordenadas de origen y destino de la jugada.
    """
    print("Ingrese coordenada de origen:")
    coordenada_origen = pedir_coordenadas(n)

    print("Ingrese coordenada de destino:")
    coordenada_destino = pedir_coordenadas(n)

    return coordenada_origen, coordenada_destino


def hay_triple_repeticion(historial, estado):
    """Registra un estado y comprueba si aparece por tercera vez.

    Args:
        historial (list): Estados registrados durante la partida.
        estado (tuple): Estado actual del tablero y jugador en turno.

    Returns:
        bool: True si el estado aparece al menos tres veces.
    """
    historial.append(estado)
    return historial.count(estado) >= 3


def mostrar_resultado(tablero):
    """Muestra el resultado final de una partida de Attax.

    Args:
        tablero (list[list[str]]): Estado final del tablero.

    Returns:
        None: La función únicamente muestra el resultado en pantalla.
    """
    fichas_a, fichas_b = contar_fichas(tablero)
    ganador = obtener_ganador(tablero)

    if ganador == "A":
        print(f"El ganador es A con {fichas_a} fichas")
    elif ganador == "B":
        print(f"El ganador es B con {fichas_b} fichas")
    else:
        print(f"Empate con {fichas_a} fichas por jugador")


def Mov_val(tablero, fila, columna, n):
    """Obtiene los movimientos válidos desde una posición del tablero.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.
        fila (int): Fila de origen.
        columna (int): Columna de origen.
        n (int): Tamaño del tablero.

    Returns:
        list[tuple[int, int]]: Coordenadas de destinos válidos.
    """
    mov = []

    for i in range(-2, 3):
        for j in range(-2, 3):
            if i == 0 and j == 0:
                continue

            dist = max(abs(i), abs(j))

            if dist == 1 or dist == 2:
                nueva_fila = fila + i
                nueva_columna = columna + j

                dentro_filas = 0 <= nueva_fila < n
                dentro_columnas = 0 <= nueva_columna < n

                if (
                    dentro_filas
                    and dentro_columnas
                    and tablero[nueva_fila][nueva_columna] == "."
                ):
                    mov.append((nueva_fila, nueva_columna))

    return mov


def Mov_ficha(tablero, fila, columna, nuevafila, nuevacolumna):
    """Realiza el movimiento de una ficha según su distancia.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.
        fila (int): Fila de origen.
        columna (int): Columna de origen.
        nuevafila (int): Fila de destino.
        nuevacolumna (int): Columna de destino.

    Returns:
        None: Modifica directamente el tablero.
    """
    i = abs(nuevafila - fila)
    j = abs(nuevacolumna - columna)
    dist = max(i, j)

    if dist == 2:
        tablero[nuevafila][nuevacolumna] = tablero[fila][columna]
        tablero[fila][columna] = "."
    elif dist == 1:
        tablero[nuevafila][nuevacolumna] = tablero[fila][columna]


def Capturar(tablero, fila, columna, jugador, n):
    """Convierte las fichas rivales adyacentes a la ficha jugada.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.
        fila (int): Fila de la ficha jugada.
        columna (int): Columna de la ficha jugada.
        jugador (str): Jugador que realizó el movimiento.
        n (int): Tamaño del tablero.

    Returns:
        None: Modifica directamente el tablero.
    """
    for i in range(-1, 2):
        for j in range(-1, 2):
            nueva_fila = fila + i
            nueva_columna = columna + j

            dentro_filas = 0 <= nueva_fila < n
            dentro_columnas = 0 <= nueva_columna < n

            if dentro_filas and dentro_columnas:
                casilla = tablero[nueva_fila][nueva_columna]

                if casilla != "." and casilla != jugador:
                    tablero[nueva_fila][nueva_columna] = jugador


def tiene_movimientos(tablero, jugador, n):
    """Comprueba si un jugador tiene al menos un movimiento válido.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.
        jugador (str): Jugador cuyas fichas se revisarán.
        n (int): Tamaño del tablero.

    Returns:
        bool: True si el jugador tiene al menos un movimiento válido;
        False en caso contrario.
    """
    for fila in range(n):
        for columna in range(n):
            if tablero[fila][columna] == jugador:
                movimientos = Mov_val(tablero, fila, columna, n)

                if movimientos:
                    return True

    return False


def obtener_movimientos(tablero, jugador):
    """Genera todas las jugadas legales de un jugador usando Mov_val.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.
        jugador (str): Jugador cuyas fichas se revisarán.

    Returns:
        list[tuple]: Jugadas ((fila, columna), (nueva_fila, nueva_columna)),
        con índices desde 0. Se conserva cada combinación origen-destino.
    """
    n = len(tablero)
    jugadas = []

    for fila in range(n):
        for columna in range(n):
            if tablero[fila][columna] == jugador:
                for destino in Mov_val(tablero, fila, columna, n):
                    jugadas.append(((fila, columna), destino))

    return jugadas


def aplicar_jugada(tablero, jugada, jugador):
    """Aplica una jugada legal y sus conversiones con las reglas existentes.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.
        jugada (tuple): Origen y destino previamente validados.
        jugador (str): Jugador que realiza el movimiento.

    Returns:
        None: Modifica directamente el tablero.
    """
    (fila, columna), (nueva_fila, nueva_columna) = jugada
    Mov_ficha(tablero, fila, columna, nueva_fila, nueva_columna)
    Capturar(tablero, nueva_fila, nueva_columna, jugador, len(tablero))


def simular_jugada(tablero, jugada, jugador):
    """Aplica una jugada legal en una copia independiente del tablero.

    Args:
        tablero (list[list[str]]): Estado que se desea explorar.
        jugada (tuple): Coordenadas de origen y destino de una jugada legal.
        jugador (str): Jugador que realiza el movimiento.

    Returns:
        list[list[str]]: Nuevo tablero; el original permanece intacto.
    """
    copia = [fila.copy() for fila in tablero]
    aplicar_jugada(copia, jugada, jugador)
    return copia


def evaluar_heuristica(tablero, agente):
    """Estima una posición no terminal desde el punto de vista del agente.

    Usa 10 por la diferencia de fichas y 1 por la diferencia de movilidad.
    La movilidad cuenta jugadas origen-destino, aunque dos clonaciones
    distintas puedan producir el mismo tablero. Más fichas acercan al
    objetivo del juego; más jugadas ofrecen alternativas para responder.

    Args:
        tablero (list[list[str]]): Posición no terminal por evaluar.
        agente (str): Jugador controlado por la IA, "A" o "B".

    Returns:
        int: Puntaje positivo si la posición favorece al agente.
    """
    rival = cambiar_turno(agente)
    fichas_a, fichas_b = contar_fichas(tablero)
    diferencia_fichas = fichas_a - fichas_b

    if agente == "B":
        diferencia_fichas = -diferencia_fichas

    movilidad_agente = len(obtener_movimientos(tablero, agente))
    movilidad_rival = len(obtener_movimientos(tablero, rival))

    return (
        PESO_FICHAS * diferencia_fichas
        + PESO_MOVILIDAD * (movilidad_agente - movilidad_rival)
    )


def evaluar_terminal(tablero, jugador, agente, historial,
                     turnos_sin_movimiento):
    """Evalúa las condiciones de término antes de utilizar la heurística.

    Args:
        tablero (list[list[str]]): Estado que se desea evaluar.
        jugador (str): Jugador al que corresponde el turno.
        agente (str): Jugador desde cuya perspectiva se evalúa.
        historial (list): Estados de la partida y de esta rama de búsqueda,
            incluyendo el estado actual una vez por cada aparición.
        turnos_sin_movimiento (int): Pases consecutivos anteriores.

    Returns:
        float | int | None: inf por victoria, -inf por derrota, 0 por
        empate o None si la partida continúa. Los infinitos superan
        cualquier heurística, independientemente del tamaño del tablero.
    """
    if (
        tablero_lleno(tablero)
        or jugador_sin_fichas(tablero, "A")
        or jugador_sin_fichas(tablero, "B")
        or turnos_sin_movimiento >= 2
    ):
        ganador = obtener_ganador(tablero)

        if ganador is None:
            return 0
        if ganador == agente:
            return inf
        return -inf

    # Consultar no vuelve a registrar el estado: ya lo agregó el padre.
    # Como en la partida real, el término por fichas o pases se revisa antes.
    estado = obtener_estado(tablero, jugador)
    if historial.count(estado) >= 3:
        return 0

    return None


def minimax(tablero, jugador, agente, profundidad, alpha, beta, historial,
            turnos_sin_movimiento=0, estadisticas=None):
    """Evalúa recursivamente una posición con Minimax y poda Alfa-Beta.

    Args:
        tablero (list[list[str]]): Estado que se desea explorar.
        jugador (str): Jugador al que corresponde el turno en este nodo.
        agente (str): Jugador que maximiza; su adversario minimiza.
        profundidad (int): Movimientos restantes por explorar. Un pase
            obligatorio cambia el turno sin consumir profundidad.
        alpha (float): Mejor valor garantizado hasta ahora al maximizador.
        beta (float): Mejor valor garantizado hasta ahora al minimizador.
        historial (list): Estados reales y de esta rama, incluido el actual.
        turnos_sin_movimiento (int): Cantidad de pases consecutivos.
        estadisticas (dict | None): Contadores opcionales de nodos y podas.

    Returns:
        float | int: Valor de la posición desde la perspectiva del agente.
    """
    if estadisticas is not None:
        estadisticas["nodos"] += 1

    resultado = evaluar_terminal(
        tablero, jugador, agente, historial, turnos_sin_movimiento
    )
    if resultado is not None:
        return resultado

    rival = cambiar_turno(jugador)
    jugadas = obtener_movimientos(tablero, jugador)

    # Un pase no es una derrota. Dos pases seguidos sí terminan la partida.
    # Se resuelven incluso en profundidad 0, antes de aplicar la heurística.
    if not jugadas:
        estado = obtener_estado(tablero, rival)
        nuevo_historial = historial + [estado]
        return minimax(
            tablero, rival, agente, profundidad, alpha, beta,
            nuevo_historial, turnos_sin_movimiento + 1, estadisticas
        )

    if profundidad <= 0:
        return evaluar_heuristica(tablero, agente)

    maximiza = jugador == agente
    mejor_puntaje = -inf if maximiza else inf

    for jugada in jugadas:
        nuevo_tablero = simular_jugada(tablero, jugada, jugador)
        estado = obtener_estado(nuevo_tablero, rival)
        # Cada rama tiene su propio historial; no contamina otras jugadas.
        nuevo_historial = historial + [estado]
        puntaje = minimax(
            nuevo_tablero, rival, agente, profundidad - 1, alpha, beta,
            nuevo_historial, 0, estadisticas
        )

        if maximiza:
            mejor_puntaje = max(mejor_puntaje, puntaje)
            alpha = max(alpha, mejor_puntaje)
        else:
            mejor_puntaje = min(mejor_puntaje, puntaje)
            beta = min(beta, mejor_puntaje)

        # El adversario ya dispone de una alternativa igual o mejor;
        # las jugadas restantes de este nodo no cambiarían su decisión.
        if beta <= alpha:
            if estadisticas is not None:
                estadisticas["podas"] += 1
            break

    return mejor_puntaje


def mejor_movimiento(tablero, agente, profundidad, historial=None,
                     estadisticas=None):
    """Selecciona la mejor jugada del agente mediante Minimax Alfa-Beta.

    Args:
        tablero (list[list[str]]): Estado actual del tablero.
        agente (str): Jugador que debe elegir su movimiento, "A" o "B".
        profundidad (int): Límite de movimientos, incluida la jugada elegida.
        historial (list | None): Historial real, incluido el estado actual.
            Si se omite, se considera que el estado aparece por primera vez.
        estadisticas (dict | None): Recibe nodos visitados (incluida la raíz)
            y cortes Alfa-Beta. Sus contadores se reinician en cada búsqueda.

    Returns:
        tuple | None: Jugada ((fila, columna), (nueva_fila, nueva_columna))
        o None si la partida terminó o el agente debe pasar. En igualdad
        de puntajes se elige la primera jugada generada.

    Raises:
        ValueError: Si la profundidad no es un entero positivo o el agente
            no es "A" ni "B".
    """
    if not isinstance(profundidad, int) or profundidad < 1:
        raise ValueError("La profundidad debe ser un entero mayor o igual a 1")

    rival = cambiar_turno(agente)
    if historial is None:
        historial = [obtener_estado(tablero, agente)]

    if estadisticas is not None:
        estadisticas["nodos"] = 1
        estadisticas["podas"] = 0

    if evaluar_terminal(tablero, agente, agente, historial, 0) is not None:
        return None

    mejor_puntaje = -inf
    movimiento = None
    alpha = -inf
    beta = inf

    for jugada in obtener_movimientos(tablero, agente):
        nuevo_tablero = simular_jugada(tablero, jugada, agente)
        estado = obtener_estado(nuevo_tablero, rival)
        nuevo_historial = historial + [estado]
        puntaje = minimax(
            nuevo_tablero, rival, agente, profundidad - 1, alpha, beta,
            nuevo_historial, 0, estadisticas
        )

        # Elegir también una jugada cuando todas conducen a una derrota.
        if movimiento is None or puntaje > mejor_puntaje:
            mejor_puntaje = puntaje
            movimiento = jugada

        alpha = max(alpha, mejor_puntaje)
        if beta <= alpha:
            if estadisticas is not None:
                estadisticas["podas"] += 1
            break

    return movimiento


def pedir_jugador_agente():
    """Permite conservar dos humanos o asignar A o B al agente.

    Returns:
        str | None: "A" o "B" para la IA, o None para dos humanos.
    """
    print("1. Humano vs humano")
    print("2. Agente A vs humano B")
    print("3. Humano A vs agente B")

    while True:
        modo = input("Seleccione modo de juego (1, 2 o 3): ").strip()

        if modo == "1":
            return None
        if modo == "2":
            return "A"
        if modo == "3":
            return "B"

        print("Modo no válido")


def pedir_profundidad():
    """Solicita el límite de movimientos que explorará el agente.

    Returns:
        int: Profundidad mayor o igual a 1.
    """
    while True:
        try:
            profundidad = int(input(
                "Ingrese profundidad máxima (recomendado: 2): "
            ))

            if profundidad >= 1:
                return profundidad

            print("La profundidad debe ser mayor o igual a 1")

        except ValueError:
            print("Ingrese un numero entero")


def juego_ataxx():
    """Ejecuta una partida de Attax entre humanos o contra el agente.

    Gestiona los turnos, la validación de movimientos, clonaciones,
    saltos, capturas y las condiciones de término de la partida,
    incluyendo tablero lleno, jugador sin fichas, turnos consecutivos
    sin movimientos y triple repetición.

    Returns:
        None: La función ejecuta la partida mediante entrada y salida
        por consola.
    """
    n = pedir_tamano_tablero()
    agente = pedir_jugador_agente()
    profundidad = pedir_profundidad() if agente is not None else 0
    tablero = crear_tablero(n)
    jugador = "A"
    historial = []
    turnos_sin_movimiento = 0
    empate_repeticion = False

    estado_inicial = obtener_estado(tablero, jugador)
    historial.append(estado_inicial)

    while True:
        imprimir_tablero(tablero)

        if (
            tablero_lleno(tablero)
            or jugador_sin_fichas(tablero, "A")
            or jugador_sin_fichas(tablero, "B")
        ):
            break

        print(f"Turno del jugador {jugador}")

        if not tiene_movimientos(tablero, jugador, n):
            print(
                f"El jugador {jugador} no tiene movimientos. "
                "Pasa su turno."
            )
            turnos_sin_movimiento += 1

            if turnos_sin_movimiento == 2:
                break

            jugador = cambiar_turno(jugador)
            estado = obtener_estado(tablero, jugador)

            if hay_triple_repeticion(historial, estado):
                empate_repeticion = True
                break

            continue

        turnos_sin_movimiento = 0

        if jugador == agente:
            print("El agente está calculando su jugada...")
            estadisticas = {}
            jugada = mejor_movimiento(
                tablero, agente, profundidad, historial, estadisticas
            )
            (fila, columna), (nueva_fila, nueva_columna) = jugada
            print(
                f"El agente {agente} mueve de ({fila + 1}, {columna + 1}) "
                f"a ({nueva_fila + 1}, {nueva_columna + 1})"
            )
            print(
                f"Nodos revisados: {estadisticas['nodos']}. "
                f"Cortes Alfa-Beta: {estadisticas['podas']}"
            )
        else:
            while True:
                print("Ingrese coordenada de origen:")
                fila, columna = pedir_coordenadas(n)

                if tablero[fila][columna] == jugador:
                    movimientos = Mov_val(tablero, fila, columna, n)

                    if movimientos:
                        break

                    print("Esa ficha no tiene movimientos disponibles")
                else:
                    print("Debes seleccionar una ficha propia")

            while True:
                print("Ingrese coordenada de destino:")
                nueva_fila, nueva_columna = pedir_coordenadas(n)

                if (nueva_fila, nueva_columna) in movimientos:
                    break

                print("Destino no válido")

            jugada = ((fila, columna), (nueva_fila, nueva_columna))

        aplicar_jugada(tablero, jugada, jugador)

        rival = cambiar_turno(jugador)

        if tablero_lleno(tablero) or jugador_sin_fichas(tablero, rival):
            break

        jugador = cambiar_turno(jugador)
        estado = obtener_estado(tablero, jugador)

        if hay_triple_repeticion(historial, estado):
            empate_repeticion = True
            break

    imprimir_tablero(tablero)

    if empate_repeticion:
        print("Empate por triple repetición")
    else:
        mostrar_resultado(tablero)


if __name__ == "__main__":
    juego_ataxx()
