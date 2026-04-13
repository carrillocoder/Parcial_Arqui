"""
alu.py - Unidad Aritmético-Lógica (ALU) de 32 bits
Autores: Juan David Carrillo, Andres Carranza, Alejandro Moreno, Sebastian Poveda
Materia: Arquitectura de Computadores

Códigos de operación (op_code):
    0: ADD - Suma de enteros de 32 bits
    1: SUB - Resta de enteros de 32 bits
    2: AND - AND bitwise
    3: OR  - OR bitwise
    4: XOR - XOR bitwise
    5: NOT - Complemento bitwise (solo usa operando 'a', ignora 'b')
    6: SHL - Desplazamiento lógico a la izquierda ('b' posiciones)
    7: SHR - Desplazamiento lógico a la derecha ('b' posiciones)
"""

MASK_32 = 0xFFFFFFFF  # Máscara para truncar resultados a 32 bits sin signo

# Diccionario de nombres de operaciones (útil para reportes y debugging)
OP_NAMES = {
    0: "ADD",
    1: "SUB",
    2: "AND",
    3: "OR",
    4: "XOR",
    5: "NOT",
    6: "SHL",
    7: "SHR",
}


def alu(op_code, a, b=0):
    """
    Ejecuta una operación aritmética o lógica sobre enteros de 32 bits.

    Parámetros:
        op_code (int): Código de operación entre 0 y 7.
                       Ver tabla de op_codes en el encabezado del módulo.
        a (int): Primer operando (32 bits sin signo).
        b (int): Segundo operando (32 bits sin signo).
                 En NOT se ignora.
                 En SHL/SHR indica el número de posiciones de desplazamiento.

    Retorna:
        int: Resultado de la operación truncado a 32 bits sin signo (0 a 4294967295).

    Excepciones:
        ValueError: Si op_code no está en el rango [0, 7].
    """
    # Asegurar que los operandos sean enteros de 32 bits sin signo
    a = int(a) & MASK_32
    b = int(b) & MASK_32

    if op_code == 0:    # ADD: suma de 32 bits
        return (a + b) & MASK_32

    elif op_code == 1:  # SUB: resta de 32 bits (desbordamiento manejado con máscara)
        return (a - b) & MASK_32

    elif op_code == 2:  # AND: conjunción bit a bit
        return (a & b) & MASK_32

    elif op_code == 3:  # OR: disyunción bit a bit
        return (a | b) & MASK_32

    elif op_code == 4:  # XOR: disyunción exclusiva bit a bit
        return (a ^ b) & MASK_32

    elif op_code == 5:  # NOT: complemento bit a bit (niega todos los 32 bits)
        return (~a) & MASK_32

    elif op_code == 6:  # SHL: desplazamiento lógico a la izquierda
        shift = int(b % 32) if b > 0 else 1
        return (a << shift) & MASK_32

    elif op_code == 7:  # SHR: desplazamiento lógico a la derecha
        shift = int(b % 32) if b > 0 else 1
        return (a >> shift) & MASK_32

    else:
        raise ValueError(
            f"Código de operación inválido: {op_code}. "
            f"Debe ser un entero entre 0 y 7."
        )
