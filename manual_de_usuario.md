# Manual de Usuario: Simulador de Sistema Operativo
**Grupo: Cache me if you can**

## Ejecutar el simulador 
Ver README.md explicación completa

## Conociendo la Interfaz
Cuando abrís el simulador, verás una ventana dividida en tres grandes áreas:

1.  **Izquierda (Memoria Principal):**
    *   Aquí ves la memoria RAM dividida en "cajones" (particiones).
    *   Verás qué proceso está ocupando cada cajón y cuánto espacio sobra (fragmentación).
    *   La primera partición siempre es para el Sistema Operativo (SO).

2.  **Centro (CPU y Control):**
    *   **Reloj:** Muestra el tiempo actual de la simulación.
    *   **CPU:** Te dice qué proceso está usando el procesador en este momento y cuánto le falta.
    *   **Log de Eventos:** Es como una bitácora o diario. Escribe todo lo que va pasando (ej: "Proceso P1 llegó", "Proceso P2 terminó").

3.  **Derecha (Las Colas):**
    *   Aquí ves dónde están esperando los procesos.
    *   **Nuevos:** Acaban de llegar.
    *   **Listos (Memoria):** Ya tienen memoria y esperan turno para CPU.
    *   **Suspendidos (Disco):** Quieren entrar pero no hay memoria RAM, así que esperan en el disco.
    *   **Terminados:** Ya finalizaron su trabajo.
    *   **Tiempos de Espera:** Un cuadro extra para ver cuánto tiempo lleva esperando cada uno.

## Guía Paso a Paso

### 1. Cargar los Procesos
Lo primero es cargar el archivo csv con los procesos
*   Hacé clic en el botón **"Cargar CSV"**.
*   Elige un archivo `.csv` que tenga la lista de procesos 
*   Si el archivo es válido, verás un mensaje de confirmación en el Log.

### 2. Iniciar la Simulación
Tienes dos formas de avanzar:

*   **Modo Manual ("Siguiente Paso"):** Hacé clic en este botón para avanzar el reloj un segundo a la vez. Es ideal para ver en cámara lenta qué decisión toma el sistema en cada instante.
*   **Modo Automático ("Auto-Ejecutar"):** Si hacés clic aquí, el simulador avanza solo (un paso por segundo). Puedes pausarlo volviendo a hacer clic en el mismo botón.

### 3. Observar qué pasa
Mientras corre el tiempo, fíjate en:
*   Cómo los procesos saltan de "Nuevos" a "Listos" si hay espacio en la tabla de Memoria.
*   Cómo el proceso en CPU cambia si llega uno más corto (eso es el algoritmo SRTF actuando).
*   Cómo se liberan las particiones de memoria cuando un proceso termina.

### 4. Finalizar
Cuando todos los procesos terminen, el simulador te avisará y mostrará una **Tabla de Resultados**.
Ahí podrás ver:
*   A qué hora llegó cada uno.
*   Cuánto tiempo tuvo que esperar.
*   Cuánto tardó en total (Retorno).
*   El rendimiento general del sistema.

### Botón de Pánico
Si quieres empezar de cero, simplemente presiona **"Reiniciar"**. Esto borra todo y te deja cargar un archivo nuevo.

---
**Nota sobre el funcionamiento del simulador:**
*   El sistema usa **Best-Fit** para la memoria: siempre busca el hueco donde el proceso entre más ajustado para desperdiciar menos espacio.
*   Usa **SRTF** para el procesador: siempre le da prioridad al proceso que le falte menos tiempo para terminar.
