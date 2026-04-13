"""
parallel.py - Computación paralela de operaciones ALU usando multiprocessing
Autores: Juan David Carrillo, Andres Carranza, Alejandro Moreno, Sebastian Poveda
Materia: Arquitectura de Computadores

Distribuye las operaciones ALU sobre un arreglo de pares de enteros de 32 bits
entre p procesos paralelos usando multiprocessing.Pool.

Nota: Python tiene el GIL (Global Interpreter Lock), por lo que el verdadero
paralelismo a nivel de CPU solo se logra con multiprocessing (procesos separados),
no con threading (hilos). Por eso usamos Pool en lugar de ThreadPool.
"""

import multiprocessing
import time

from alu import alu

# Todas las operaciones ALU disponibles
ALL_OPS = list(range(8))  # 0=ADD, 1=SUB, 2=AND, 3=OR, 4=XOR, 5=NOT, 6=SHL, 7=SHR


def process_chunk(args):
    """
    Ejecuta todas las operaciones ALU sobre un fragmento (chunk) del arreglo.

    Esta función es ejecutada en paralelo por cada proceso del Pool.
    Recibe los datos como una tupla (patrón necesario para pool.map).

    Parámetros:
        args (tuple): Tupla de dos elementos:
            - chunk (list[tuple[int,int]]): Lista de pares (a, b) de 32 bits.
            - op_codes (list[int]): Lista de códigos de operación a ejecutar.

    Retorna:
        int: Cantidad total de operaciones completadas en este chunk.

    Excepciones:
        Propaga ValueError de alu() si algún op_code es inválido.
    """
    chunk, op_codes = args
    count = 0
    for a, b in chunk:
        for op in op_codes:
            alu(op, a, b)
            count += 1
    return count


def run_parallel_alu(pairs, p):
    """
    Ejecuta todas las operaciones ALU sobre el arreglo completo usando p procesos.

    Divide el arreglo en p fragmentos de igual tamaño (el último fragmento absorbe
    el residuo si N no es divisible por p). Usa multiprocessing.Pool para ejecutar
    process_chunk() en paralelo. Para p=1 evita el overhead del Pool.

    Parámetros:
        pairs (list[tuple[int,int]]): Lista de N pares (a, b) de enteros de 32 bits.
        p (int): Número de procesos paralelos. Debe ser mayor que 0.

    Retorna:
        tuple[float, int]:
            - tiempo (float): Tiempo de ejecución en segundos.
            - total_ops (int): Total de operaciones ALU completadas.

    Excepciones:
        ValueError: Si p <= 0.
    """
    if p <= 0:
        raise ValueError(f"El número de procesos p debe ser >= 1. Se recibió: {p}")

    n = len(pairs)

    # Dividir el arreglo en p fragmentos
    chunk_size = n // p
    chunks = []
    for i in range(p):
        start_idx = i * chunk_size
        # El último fragmento toma el residuo
        end_idx = start_idx + chunk_size if i < p - 1 else n
        chunks.append(pairs[start_idx:end_idx])

    # Construir argumentos para cada proceso (un (chunk, ops) por proceso)
    args = [(chunk, ALL_OPS) for chunk in chunks]

    start = time.time()

    if p == 1:
        # Ejecución secuencial pura (sin overhead de creación de procesos)
        results = [process_chunk(arg) for arg in args]
    else:
        # Ejecución paralela: Pool crea p procesos y distribuye el trabajo
        with multiprocessing.Pool(processes=p) as pool:
            results = pool.map(process_chunk, args)

    elapsed = time.time() - start
    total_ops = sum(results)

    return elapsed, total_ops


def medir_speedup(pairs, p_values=(1, 2, 4)):
    """
    Mide el tiempo, speedup y eficiencia de la ALU paralela para distintos valores de p.

    Speedup  = T1 / Tp   (cuánto más rápido es p procesos respecto a 1)
    Eficiencia = Speedup / p  (fracción del speedup ideal que se logra)

    Parámetros:
        pairs (list[tuple[int,int]]): Pares de enteros de 32 bits a procesar.
        p_values (iterable[int]): Valores de p a probar. Por defecto (1, 2, 4).

    Retorna:
        dict[int, dict]: Diccionario con clave p y valor dict con:
            'tiempo' (float), 'speedup' (float), 'eficiencia' (float), 'ops' (int).

    Excepciones:
        No lanza excepciones propias; propaga las de run_parallel_alu().
    """
    resultados = {}
    t1 = None

    for p in p_values:
        print(f"  Ejecutando con p={p} proceso(s)...", end=" ", flush=True)
        t, ops = run_parallel_alu(pairs, p)

        if p == 1:
            t1 = t  # Tiempo base de referencia (secuencial)

        speedup    = t1 / t if t > 0 else 0.0
        eficiencia = speedup / p

        resultados[p] = {
            "tiempo":     t,
            "speedup":    speedup,
            "eficiencia": eficiencia,
            "ops":        ops,
        }

        print(f"tiempo={t:.4f}s  speedup={speedup:.2f}x  efic={eficiencia:.2%}")

    return resultados
