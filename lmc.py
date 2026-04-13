"""
lmc.py - Simulador del Little Man Computer (LMC)
Autores: Juan David Carrillo, Andres Carranza, Alejandro Moreno, Sebastian Poveda
Materia: Arquitectura de Computadores

El LMC es un modelo educativo de procesador simplificado.
Cada instrucción es un entero de 3 dígitos (000-999).

Tabla de instrucciones:
    1xx -> ADD: ACC = ACC + mem[xx]
    2xx -> SUB: ACC = ACC - mem[xx]
    3xx -> STA: mem[xx] = ACC  (store)
    5xx -> LDA: ACC = mem[xx]  (load)
    6xx -> BRA: PC = xx        (salto incondicional)
    7xx -> BRZ: si ACC==0, PC = xx  (salto si cero)
    901 -> OUT: imprime ACC
    902 -> IN:  lee entero y lo guarda en ACC
    000 -> HLT: detiene la ejecución
"""

MEMORY_SIZE = 100   # El LMC tiene exactamente 100 celdas de memoria (00–99)
MAX_STEPS   = 10_000  # Límite de ciclos para detectar bucles infinitos


def run_lmc(memory, verbose=False):
    """
    Simula el ciclo fetch-decode-execute del Little Man Computer.

    El ciclo funciona así en cada paso:
        1. FETCH:   Lee la instrucción en mem[PC] y avanza PC.
        2. DECODE:  Extrae opcode = instrucción // 100 y dirección = instrucción % 100.
        3. EXECUTE: Ejecuta la operación correspondiente (ADD, SUB, STA, LDA, etc.).

    Parámetros:
        memory (list[int]): Lista de exactamente 100 enteros (instrucciones y datos).
                            Valores válidos: 0 a 999.
        verbose (bool): Si es True, imprime cada instrucción ejecutada con su efecto.

    Retorna:
        list[int]: Lista con todos los valores enviados a OUT durante la ejecución.

    Excepciones:
        ValueError:   Si la memoria no tiene exactamente 100 celdas.
        RuntimeError: Si se supera MAX_STEPS (posible bucle infinito).
    """
    if len(memory) != MEMORY_SIZE:
        raise ValueError(
            f"La memoria debe tener exactamente {MEMORY_SIZE} celdas. "
            f"Se recibieron {len(memory)}."
        )

    mem     = list(memory)  # Copia de trabajo (no modifica el original)
    acc     = 0             # Acumulador (único registro de usuario en LMC)
    pc      = 0             # Program Counter: apunta a la siguiente instrucción
    outputs = []            # Acumula los valores emitidos por OUT
    steps   = 0             # Contador de ciclos ejecutados

    while steps < MAX_STEPS:
        # FETCH: leer instrucción y avanzar PC
        instruction = mem[pc]
        current_pc  = pc
        pc         += 1
        steps      += 1

        # DECODE: separar opcode y dirección/subcódigo
        opcode  = instruction // 100
        address = instruction % 100

        # EXECUTE
        if instruction == 0:        # HLT: detener ejecución
            if verbose:
                print(f"  [{current_pc:02d}] HLT → Ejecución detenida")
            break

        elif opcode == 1:           # ADD mem[address]
            acc = (acc + mem[address]) % 1000
            if verbose:
                print(f"  [{current_pc:02d}] ADD mem[{address:02d}]={mem[address]:3d} → ACC={acc}")

        elif opcode == 2:           # SUB mem[address]
            acc = (acc - mem[address]) % 1000
            if verbose:
                print(f"  [{current_pc:02d}] SUB mem[{address:02d}]={mem[address]:3d} → ACC={acc}")

        elif opcode == 3:           # STA mem[address]
            mem[address] = acc
            if verbose:
                print(f"  [{current_pc:02d}] STA mem[{address:02d}] ← ACC={acc}")

        elif opcode == 5:           # LDA mem[address]
            acc = mem[address]
            if verbose:
                print(f"  [{current_pc:02d}] LDA mem[{address:02d}]={mem[address]:3d} → ACC={acc}")

        elif opcode == 6:           # BRA: salto incondicional
            pc = address
            if verbose:
                print(f"  [{current_pc:02d}] BRA → PC={address}")

        elif opcode == 7:           # BRZ: salto si acumulador es cero
            if acc == 0:
                pc = address
                if verbose:
                    print(f"  [{current_pc:02d}] BRZ (tomado)   → PC={address}")
            else:
                if verbose:
                    print(f"  [{current_pc:02d}] BRZ (no tomado), ACC={acc}")

        elif instruction == 901:    # OUT: imprimir acumulador
            outputs.append(acc)
            print(f"  OUT: {acc}")
            if verbose:
                print(f"  [{current_pc:02d}] OUT → {acc}")

        elif instruction == 902:    # IN: leer entrada del usuario
            val = int(input("  IN: "))
            acc = val % 1000
            if verbose:
                print(f"  [{current_pc:02d}] IN → ACC={acc}")

        else:
            # Instrucción no reconocida: se ignora (comportamiento defensivo)
            if verbose:
                print(f"  [{current_pc:02d}] Instrucción desconocida {instruction}, ignorada.")

    else:
        raise RuntimeError(
            f"Se superó el límite de {MAX_STEPS} pasos. Posible bucle infinito."
        )

    return outputs


def build_sum_program():
    """
    Construye la memoria LMC con el programa que suma los primeros 10 naturales.

    Diseño del programa:
        - Posición 00:    BRA 20          → Salta al inicio del código (evita ejecutar datos)
        - Posiciones 01-10: datos 1..10  → Los n números a sumar
        - Posición 20:    LDA 01          → Carga mem[01]=1 en ACC (inicia suma)
        - Posición 21:    ADD 02          → ACC += mem[02]=2
        - Posición 22:    ADD 03          → ACC += mem[03]=3
        - ...
        - Posición 29:    ADD 10          → ACC += mem[10]=10
        - Posición 30:    OUT             → Imprime resultado (55)
        - Posición 31:    HLT             → Detiene ejecución

    El resultado esperado es 1+2+3+4+5+6+7+8+9+10 = 55.

    Retorna:
        list[int]: Memoria de 100 celdas con el programa y datos listos para ejecutar.

    Excepciones:
        No lanza excepciones propias.
    """
    memory = [0] * MEMORY_SIZE

    # Instrucción en posición 00: saltar al código en posición 20
    memory[0] = 620   # BRA 20

    # Datos: números 1 al 10 en posiciones 01 a 10
    for i in range(1, 11):
        memory[i] = i

    # Programa de suma secuencial (posiciones 20 a 31)
    memory[20] = 501  # LDA 01  → ACC = 1
    memory[21] = 102  # ADD 02  → ACC = 1 + 2
    memory[22] = 103  # ADD 03  → ACC = 3 + 3
    memory[23] = 104  # ADD 04  → ACC = 6 + 4
    memory[24] = 105  # ADD 05  → ACC = 10 + 5
    memory[25] = 106  # ADD 06  → ACC = 15 + 6
    memory[26] = 107  # ADD 07  → ACC = 21 + 7
    memory[27] = 108  # ADD 08  → ACC = 28 + 8
    memory[28] = 109  # ADD 09  → ACC = 36 + 9
    memory[29] = 110  # ADD 10  → ACC = 45 + 10 = 55
    memory[30] = 901  # OUT     → Imprime 55
    memory[31] = 0    # HLT     → Fin

    return memory
