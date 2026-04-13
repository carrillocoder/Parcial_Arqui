========================================================
README - PARCIAL ARQUITECTURA DE COMPUTADORES
========================================================
Integrantes:
  - Juan David Carrillo
  - Andres Carranza
  - Alejandro Moreno
  - Sebastian Poveda

Materia: Arquitectura de Computadores
Fecha  : Abril 2026

--------------------------------------------------------
ESTRUCTURA DE ARCHIVOS
--------------------------------------------------------
parcial/
    alu.py        -> Módulo ALU: operaciones aritméticas y lógicas de 32 bits
    lmc.py        -> Módulo LMC: simulador del Little Man Computer
    parallel.py   -> Módulo paralelo: cómputo distribuido con multiprocessing
    main.py       -> Punto de entrada principal (ejecutar este archivo)
    README.txt    -> Este archivo

--------------------------------------------------------
REQUISITOS
--------------------------------------------------------
- Python 3.8 o superior
- No requiere dependencias externas (solo biblioteca estándar de Python)
  Módulos usados: random, time, multiprocessing

--------------------------------------------------------
CÓMO EJECUTAR
--------------------------------------------------------
Desde la carpeta raíz del proyecto:

    python main.py

El programa ejecuta automáticamente las tres tareas en secuencia:
  Tarea 1: ALU + análisis ILP
  Tarea 2: Simulación LMC (suma de primeros 10 naturales)
  Tarea 3: Paralelismo y speedup para p=1, 2, 4

--------------------------------------------------------
CÓDIGOS DE OPERACIÓN ALU (alu.py)
--------------------------------------------------------
op_code | Operación | Descripción
--------|-----------|-------------------------------------
   0    |   ADD     | Suma: (a + b) & 0xFFFFFFFF
   1    |   SUB     | Resta: (a - b) & 0xFFFFFFFF
   2    |   AND     | AND bitwise: a & b
   3    |   OR      | OR bitwise: a | b
   4    |   XOR     | XOR bitwise: a ^ b
   5    |   NOT     | Complemento bitwise: (~a) & 0xFFFFFFFF
   6    |   SHL     | Desplazamiento izquierda: (a << b) & 0xFFFFFFFF
   7    |   SHR     | Desplazamiento derecha: a >> b

Todos los resultados se truncan a 32 bits sin signo (máscara 0xFFFFFFFF).
El parámetro 'b' en NOT es ignorado.
En SHL/SHR, 'b' indica el número de posiciones (módulo 32).

Ejemplo de uso:
    from alu import alu
    resultado = alu(0, 100, 200)   # ADD: retorna 300
    resultado = alu(5, 0xFF, 0)    # NOT: retorna 0xFFFFFF00

--------------------------------------------------------
INSTRUCCIONES LMC (lmc.py)
--------------------------------------------------------
Instrucción | Código | Descripción
------------|--------|------------------------------------
ADD  mem[xx]|  1xx   | ACC = ACC + mem[xx]
SUB  mem[xx]|  2xx   | ACC = ACC - mem[xx]
STA  mem[xx]|  3xx   | mem[xx] = ACC  (store)
LDA  mem[xx]|  5xx   | ACC = mem[xx]  (load)
BRA  xx     |  6xx   | PC = xx  (salto incondicional)
BRZ  xx     |  7xx   | si ACC == 0, PC = xx
OUT         |  901   | Imprime valor de ACC
IN          |  902   | Lee entero de teclado y lo guarda en ACC
HLT         |  000   | Detiene la ejecución

La memoria LMC tiene 100 celdas (posiciones 00–99).
El acumulador (ACC) es el único registro del usuario.
Los valores de memoria son enteros de 0 a 999.

--------------------------------------------------------
PROGRAMA LMC INCLUIDO (suma de 1 a 10)
--------------------------------------------------------
El programa suma los primeros 10 números naturales almacenados
en posiciones de memoria 01 a 10 y muestra el resultado en OUT.

Resultado esperado: 55

Diseño de la memoria:
  mem[00] = 620  -> BRA 20  (salta al código en posición 20)
  mem[01] = 1    -> dato
  mem[02] = 2    -> dato
  ...
  mem[10] = 10   -> dato
  mem[20] = 501  -> LDA 01  (ACC = 1)
  mem[21] = 102  -> ADD 02  (ACC = 1+2)
  mem[22] = 103  -> ADD 03  (ACC = 3+3)
  ...
  mem[29] = 110  -> ADD 10  (ACC = 45+10 = 55)
  mem[30] = 901  -> OUT     (imprime 55)
  mem[31] = 000  -> HLT     (fin)

--------------------------------------------------------
NOTAS SOBRE EL PARALELISMO (parallel.py)
--------------------------------------------------------
- Python tiene el GIL (Global Interpreter Lock), que impide
  verdadero paralelismo a nivel de CPU con hilos (threading).
- Por eso se usa multiprocessing.Pool, que crea procesos
  independientes (uno por core) y los coordina.
- El overhead de creación de procesos y comunicación entre
  ellos puede reducir el speedup real respecto al teórico.
- En máquinas con pocos cores (< 4), el speedup para p=4
  puede ser menor que para p=2.

--------------------------------------------------------
ANÁLISIS ILP (Tarea 1)
--------------------------------------------------------
Pipeline de 4 etapas: Fetch → Decode → Execute → Write-back
Latencias: unitarias (1 ciclo por etapa)

  Sin pipeline: CPI = 4  → throughput = frecuencia / 4
  Con pipeline: CPI ≈ 1  → throughput = frecuencia / 1
  Speedup teórico: ~4x

El throughput real medido en Python es menor al teórico debido
al overhead del intérprete. Un procesador real con pipeline
de 4 etapas y ejecución en hardware lograría aproximarse al 4x.
