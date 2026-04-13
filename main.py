"""
main.py - Punto de entrada principal del parcial
Autores: Juan David Carrillo, Andres Carranza, Alejandro Moreno, Sebastian Poveda
Materia: Arquitectura de Computadores

Integra y ejecuta las cuatro tareas del parcial:
    Tarea 1: Implementación de la ALU y análisis de ILP
    Tarea 2: Simulación del Little Man Computer (LMC)
    Tarea 3: Computación en paralelo y análisis de speedup
    Tarea 4: Modularidad (resuelta por la estructura de archivos del proyecto)
"""

import random
import time
import multiprocessing

from alu      import alu, OP_NAMES
from lmc      import run_lmc, build_sum_program
from parallel import medir_speedup

# ---------------------------------------------------------------------------
# Constantes globales
# ---------------------------------------------------------------------------
N_PAIRS  = 1_000_000   # Número de pares aleatorios a generar
SEED     = 42          # Semilla para reproducibilidad
MAX_32   = 0xFFFFFFFF  # Valor máximo de un entero de 32 bits sin signo


# ---------------------------------------------------------------------------
# Función auxiliar: generación de datos
# ---------------------------------------------------------------------------

def generate_pairs(n, seed=SEED):
    """
    Genera n pares aleatorios de enteros de 32 bits sin signo.

    Parámetros:
        n    (int): Cantidad de pares a generar.
        seed (int): Semilla para reproducibilidad de resultados.

    Retorna:
        list[tuple[int,int]]: Lista de n tuplas (a, b) con valores en [0, 2^32-1].

    Excepciones:
        No lanza excepciones propias.
    """
    rng = random.Random(seed)
    return [(rng.randint(0, MAX_32), rng.randint(0, MAX_32)) for _ in range(n)]


# ---------------------------------------------------------------------------
# Tarea 1: ALU y análisis ILP
# ---------------------------------------------------------------------------

def tarea1_alu_ilp(pairs):
    """
    Ejecuta todas las operaciones ALU sobre el arreglo y analiza el ILP teórico.

    Mide el tiempo real de ejecución secuencial y calcula el throughput teórico
    para un pipeline de 4 etapas (Fetch, Decode, Execute, Write-back) con
    latencias unitarias, comparando CPI=4 (sin pipeline) vs CPI=1 (con pipeline).

    Parámetros:
        pairs (list[tuple[int,int]]): Pares de enteros de 32 bits.

    Retorna:
        dict: Métricas con claves 't_real', 'total_ops', 'throughput_real',
              'tp_sin_pipeline', 'tp_con_pipeline', 'speedup_ilp'.

    Excepciones:
        No lanza excepciones propias; propaga las de alu().
    """
    print("\n" + "=" * 60)
    print("TAREA 1: ALU e ILP (Instruction-Level Parallelism)")
    print("=" * 60)

    n       = len(pairs)
    op_list = list(range(8))  # Todas las operaciones: 0..7

    # ---- Medición de tiempo real (ejecución secuencial) ----
    start = time.time()
    for a, b in pairs:
        for op in op_list:
            alu(op, a, b)
    t_real = time.time() - start

    total_ops        = n * len(op_list)           # 1 000 000 pares × 8 ops
    throughput_real  = total_ops / t_real

    print(f"  Pares generados       : {n:>12,}")
    print(f"  Operaciones totales   : {total_ops:>12,}")
    print(f"  Tiempo real           : {t_real:>12.4f} s")
    print(f"  Throughput real       : {throughput_real:>12,.0f} ops/s")

    # ---- Análisis ILP teórico (pipeline de 4 etapas, latencias unitarias) ----
    #
    # Sin pipeline:    cada instrucción ocupa 4 ciclos → CPI = 4
    #   ciclos_total = N × 4
    #
    # Con pipeline ideal: después de llenar el pipeline (3 ciclos de latencia),
    #   cada ciclo completa 1 instrucción → CPI ≈ 1
    #   ciclos_total = N + 3  (≈ N para N muy grande)

    ciclos_sin = total_ops * 4
    ciclos_con = total_ops + 3

    # Estimamos el tiempo de 1 ciclo a partir de la medición real
    # (asumiendo que la ejecución real equivale aproximadamente a sin pipeline)
    ciclo_s = t_real / ciclos_sin   # segundos por ciclo

    t_sin_pipeline = ciclos_sin * ciclo_s   # = t_real (por construcción)
    t_con_pipeline = ciclos_con * ciclo_s

    tp_sin = total_ops / t_sin_pipeline     # ops/s sin pipeline (≡ throughput_real)
    tp_con = total_ops / t_con_pipeline     # ops/s con pipeline ideal
    speedup_ilp = tp_con / tp_sin           # ≈ 4x teórico

    print(f"\n  --- Análisis ILP (pipeline 4 etapas, latencias unitarias) ---")
    print(f"  CPI sin pipeline      : 4    (ciclos: {ciclos_sin:,})")
    print(f"  CPI con pipeline      : ~1   (ciclos: {ciclos_con:,})")
    print(f"  Tiempo sin pipeline   : {t_sin_pipeline:>10.4f} s  (= tiempo real medido)")
    print(f"  Tiempo con pipeline   : {t_con_pipeline:>10.4f} s  (estimado teórico)")
    print(f"  Throughput sin pip.   : {tp_sin:>12,.0f} ops/s")
    print(f"  Throughput con pip.   : {tp_con:>12,.0f} ops/s")
    print(f"  Speedup ILP teórico   : {speedup_ilp:.2f}x")
    print()
    print(f"  Nota: El throughput real incluye overhead del intérprete Python")
    print(f"  (llamada a funciones, acceso a diccionarios, etc.). Un procesador")
    print(f"  real con pipeline tendría un speedup cercano a 4x.")

    return {
        "t_real":           t_real,
        "total_ops":        total_ops,
        "throughput_real":  throughput_real,
        "tp_sin_pipeline":  tp_sin,
        "tp_con_pipeline":  tp_con,
        "speedup_ilp":      speedup_ilp,
    }


# ---------------------------------------------------------------------------
# Tarea 2: Simulación LMC
# ---------------------------------------------------------------------------

def tarea2_lmc():
    """
    Construye y ejecuta el programa LMC que suma los primeros 10 naturales.

    Carga la memoria con el programa generado por build_sum_program() y la ejecuta
    con run_lmc() en modo verbose para mostrar cada instrucción ejecutada.
    El resultado esperado en OUT es 55 (= 1+2+...+10).

    Retorna:
        list[int]: Valores emitidos por OUT durante la ejecución.

    Excepciones:
        No lanza excepciones propias; propaga las de run_lmc().
    """
    print("\n" + "=" * 60)
    print("TAREA 2: Simulación LMC — Suma de primeros 10 naturales")
    print("=" * 60)

    memory = build_sum_program()

    print("\n  Contenido de la memoria (posiciones relevantes):")
    print(f"    mem[00] = {memory[0]:3d}  → BRA 20 (salta al código)")
    for i in range(1, 11):
        print(f"    mem[{i:02d}] = {memory[i]:3d}  → dato: {memory[i]}")
    print(f"    mem[20] = {memory[20]:3d}  → LDA 01")
    print(f"    mem[21..29] = ADD 02..ADD 10")
    print(f"    mem[30] = {memory[30]:3d}  → OUT")
    print(f"    mem[31] = {memory[31]:3d}  → HLT")

    print("\n  Ejecución paso a paso:")
    outputs = run_lmc(memory, verbose=True)

    print(f"\n  Resultado esperado : 55")
    print(f"  Resultado obtenido : {outputs[0] if outputs else 'ERROR'}")

    if outputs and outputs[0] == 55:
        print("  Estado: CORRECTO ✓")
    else:
        print("  Estado: ERROR — revisar programa")

    return outputs


# ---------------------------------------------------------------------------
# Tarea 3: Computación en paralelo
# ---------------------------------------------------------------------------

def tarea3_paralelo(pairs):
    """
    Mide el rendimiento de las operaciones ALU con 1, 2 y 4 procesos.

    Reutiliza el arreglo de pairs generado en la Tarea 1 y llama a medir_speedup()
    para obtener los tiempos, speedup y eficiencia para p=1, 2 y 4.

    Parámetros:
        pairs (list[tuple[int,int]]): Pares de enteros de 32 bits.

    Retorna:
        dict[int, dict]: Resultados de rendimiento para cada valor de p.

    Excepciones:
        No lanza excepciones propias; propaga las de medir_speedup().
    """
    print("\n" + "=" * 60)
    print("TAREA 3: Computación en paralelo y análisis de speedup")
    print("=" * 60)
    print(f"  Cores disponibles en este sistema: {multiprocessing.cpu_count()}")
    print()

    resultados = medir_speedup(pairs, p_values=(1, 2, 4))

    # Tabla de resultados
    print("\n  --- Tabla de resultados ---")
    print(f"  {'p':>4} | {'Tiempo (s)':>12} | {'Speedup':>9} | {'Eficiencia':>11} | {'Ops totales':>14}")
    print("  " + "-" * 60)
    for p, r in resultados.items():
        print(
            f"  {p:>4} | {r['tiempo']:>12.4f} | {r['speedup']:>9.2f}x | "
            f"{r['eficiencia']:>10.2%} | {r['ops']:>14,}"
        )

    return resultados


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("PARCIAL — ARQUITECTURA DE COMPUTADORES")
    print("Grupo: Juan David Carrillo, Andres Carranza,")
    print("       Alejandro Moreno, Sebastian Poveda")
    print("=" * 60)

    # Generación de datos compartidos entre tareas
    print(f"\nGenerando {N_PAIRS:,} pares aleatorios de enteros de 32 bits...")
    t0 = time.time()
    pairs = generate_pairs(N_PAIRS)
    print(f"  Generación completada en {time.time() - t0:.2f} s")

    # Ejecutar tareas en orden
    metricas_t1   = tarea1_alu_ilp(pairs)
    salidas_lmc   = tarea2_lmc()
    metricas_t3   = tarea3_paralelo(pairs)

    print("\n" + "=" * 60)
    print("EJECUCIÓN COMPLETADA")
    print("=" * 60)
