import csv

class Proceso:
    def __init__(self, id_proc, tamano, tiempo_arribo, tiempo_irrupcion):
        self.id = id_proc
        self.tamano = tamano
        self.tiempo_arribo = tiempo_arribo
        self.tiempo_irrupcion = tiempo_irrupcion
        self.tiempo_restante = tiempo_irrupcion
        self.estado = "Nuevo"  # Nuevo, Listo, ListoSuspendido, Ejecutando, Terminado
        self.id_particion = None
        
        # Estadísticas
        self.tiempo_finalizacion = 0
        self.tiempo_espera = 0
        self.tiempo_retorno = 0

    def __repr__(self):
        return f"P{self.id}({self.estado}, TR:{self.tiempo_restante})"

class Particion:
    def __init__(self, id_part, tamano, dir_inicio):
        self.id = id_part
        self.tamano = tamano
        self.dir_inicio = dir_inicio
        self.id_proceso = None
        self.fragmentacion = 0

    def esta_libre(self):
        return self.id_proceso is None

    def asignar(self, proceso):
        self.id_proceso = proceso.id
        self.fragmentacion = self.tamano - proceso.tamano
        proceso.id_particion = self.id

    def liberar(self):
        self.id_proceso = None
        self.fragmentacion = 0

class Memoria:
    def __init__(self):
        # Particiones fijas según consigna: 50K, 150K, 250K (más 100K SO)
        # Asumimos direcciones lógicas: SO 0-99, P1 100-149, P2 150-299, P3 300-549
        self.particiones = [
            Particion(1, 50, 100),
            Particion(2, 150, 150),
            Particion(3, 250, 300)
        ]

    def best_fit(self, proceso):
        candidata = None
        min_desperdicio = float('inf')

        for part in self.particiones:
            if part.esta_libre() and part.tamano >= proceso.tamano:
                desperdicio = part.tamano - proceso.tamano
                if desperdicio < min_desperdicio:
                    min_desperdicio = desperdicio
                    candidata = part
        
        if candidata:
            candidata.asignar(proceso)
            return True
        return False

    def liberar_particion(self, id_particion):
        for part in self.particiones:
            if part.id == id_particion:
                part.liberar()
                return

class Simulador:
    def __init__(self):
        self.reloj = 0
        self.procesos = []
        self.memoria = Memoria()
        
        # Colas
        self.cola_nuevos = []
        self.cola_listos = []
        self.cola_suspendidos = [] # Listo y Suspendido
        self.cola_terminados = []
        
        self.proceso_ejecutando = None
        self.log = []

    def cargar_procesos(self, ruta_archivo):
        try:
            nuevos_procesos = []
            with open(ruta_archivo, 'r') as f:
                reader = csv.reader(f)
                for row in reader:
                    if len(row) >= 4:
                        # Nuevo orden: ID, TA, Tam, TI
                        try:
                            pid = row[0] # ID alfanumérico
                            ta = int(row[1])
                            tam = int(row[2])
                            ti = int(row[3])
                            nuevos_procesos.append(Proceso(pid, tam, ta, ti))
                        except ValueError:
                            continue
            
            # Tomar solo los primeros 10
            self.procesos = nuevos_procesos[:10]
            # Ordenar por tiempo de arribo para facilitar la simulación
            self.procesos.sort(key=lambda p: p.tiempo_arribo)
            
            self.log.append(f"Cargados {len(self.procesos)} procesos.")
            return True
        except Exception as e:
            self.log.append(f"Error al cargar archivo: {e}")
            return False

    def grado_multiprogramacion(self):
        # Grado = Listos + Suspendidos + Ejecutando
        count = len(self.cola_listos) + len(self.cola_suspendidos)
        if self.proceso_ejecutando:
            count += 1
        return count

    def paso(self):
        self.log.append(f"--- Reloj: {self.reloj} ---")
        
        # 1. Nuevos -> Entrada al sistema
        # Identificar procesos que llegan en este instante
        llegadas = [p for p in self.procesos if p.tiempo_arribo == self.reloj and p.estado == "Nuevo"]
        for p in llegadas:
            self.cola_nuevos.append(p)
            self.log.append(f"Proceso {p.id} arribó.")

        # 2. Admisión (Nuevos -> Listos o Suspendidos)
        # Mientras haya lugar en el grado de multiprogramación (max 5)
        while self.cola_nuevos and self.grado_multiprogramacion() < 5:
            proc = self.cola_nuevos.pop(0)
            
            # Intentar cargar en memoria (Best-Fit)
            if self.memoria.best_fit(proc):
                proc.estado = "Listo"
                self.cola_listos.append(proc)
                self.log.append(f"Proceso {proc.id} admitido a Memoria (Listo).")
            else:
                # Si no entra en memoria, va a Suspendido
                proc.estado = "ListoSuspendido"
                self.cola_suspendidos.append(proc)
                self.log.append(f"Proceso {proc.id} admitido a Disco (ListoSuspendido).")

        # 3. Swapping (Suspendidos -> Listos)
        # Si hay huecos en memoria, intentar traer suspendidos
        # Recorremos una copia para poder modificar la lista original
        for proc in list(self.cola_suspendidos):
            if self.memoria.best_fit(proc):
                self.cola_suspendidos.remove(proc)
                proc.estado = "Listo"
                self.cola_listos.append(proc)
                self.log.append(f"Proceso {proc.id} recuperado de Disco a Memoria.")

        # 4. Planificación (SRTF)
        # Comparar proceso ejecutando con los listos
        candidato = self.proceso_ejecutando
        
        # Si el proceso ejecutando terminó en el ciclo anterior (lógica de limpieza abajo) o es None
        if candidato is None or candidato.estado == "Terminado":
            candidato = None

        # Buscar el de menor tiempo restante en cola de listos
        mejor_listo = None
        if self.cola_listos:
            # Ordenar por tiempo restante, desempatar por llegada (FCFS implícito en orden de lista)
            mejor_listo = min(self.cola_listos, key=lambda p: p.tiempo_restante)
        
        # Decidir quién ejecuta
        nuevo_ejecutando = candidato
        
        if candidato is None:
            if mejor_listo:
                nuevo_ejecutando = mejor_listo
        else:
            if mejor_listo and mejor_listo.tiempo_restante < candidato.tiempo_restante:
                nuevo_ejecutando = mejor_listo
                self.log.append(f"Proceso {candidato.id} expropiado por {mejor_listo.id}.")
        
        # Cambio de contexto si es necesario
        if nuevo_ejecutando != self.proceso_ejecutando:
            if self.proceso_ejecutando and self.proceso_ejecutando.estado == "Ejecutando":
                self.proceso_ejecutando.estado = "Listo"
                self.cola_listos.append(self.proceso_ejecutando)
            
            self.proceso_ejecutando = nuevo_ejecutando
            if self.proceso_ejecutando in self.cola_listos:
                self.cola_listos.remove(self.proceso_ejecutando)
            self.proceso_ejecutando.estado = "Ejecutando"
            self.log.append(f"Proceso {self.proceso_ejecutando.id} comienza ejecución.")

        # 5. Ejecución
        if self.proceso_ejecutando:
            self.proceso_ejecutando.tiempo_restante -= 1
            
            # 6. Terminación
            if self.proceso_ejecutando.tiempo_restante == 0:
                proc = self.proceso_ejecutando
                proc.estado = "Terminado"
                proc.tiempo_finalizacion = self.reloj + 1 # Termina al final de este ciclo
                proc.tiempo_retorno = proc.tiempo_finalizacion - proc.tiempo_arribo
                proc.tiempo_espera = proc.tiempo_retorno - proc.tiempo_irrupcion
                
                self.memoria.liberar_particion(proc.id_particion)
                self.cola_terminados.append(proc)
                # No ponemos self.proceso_ejecutando = None aquí para que la UI muestre que terminó
                # La planificación del siguiente ciclo se encarga de reemplazarlo.
                self.log.append(f"Proceso {proc.id} terminó.")

        self.reloj += 1
        return True

    def simulacion_terminada(self):
        # Termina si no hay procesos pendientes en ningún lado
        total_procesos = len(self.procesos)
        return len(self.cola_terminados) == total_procesos and total_procesos > 0

    def obtener_estadisticas(self):
        if not self.cola_terminados:
            return None
            
        prom_retorno = sum(p.tiempo_retorno for p in self.cola_terminados) / len(self.cola_terminados)
        prom_espera = sum(p.tiempo_espera for p in self.cola_terminados) / len(self.cola_terminados)
        rendimiento = len(self.cola_terminados) / self.reloj if self.reloj > 0 else 0
        
        return {
            "prom_retorno": prom_retorno,
            "prom_espera": prom_espera,
            "rendimiento": rendimiento,
            "procesos": sorted(self.cola_terminados, key=lambda p: p.id)
        }
