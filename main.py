import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import simulador

class AplicacionPrincipal:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador SO - Particiones Fijas & SRTF")
        self.root.geometry("1200x700")
        
        self.sim = simulador.Simulador()
        self.auto_running = False
        self.delay = 1000 # ms
        
        self._setup_ui()
        
    def _setup_ui(self):
        # --- Top Frame: Controls ---
        control_frame = ttk.LabelFrame(self.root, text="Controles", padding=10)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(control_frame, text="Cargar CSV", command=self.load_csv).pack(side="left", padx=5)
        self.lbl_file = ttk.Label(control_frame, text="Ningún archivo cargado")
        self.lbl_file.pack(side="left", padx=5)
        
        ttk.Separator(control_frame, orient="vertical").pack(side="left", fill="y", padx=10)
        
        self.btn_next = ttk.Button(control_frame, text="Siguiente Paso (Reloj)", command=self.next_step, state="disabled")
        self.btn_next.pack(side="left", padx=5)
        
        self.btn_auto = ttk.Button(control_frame, text="Auto-Ejecutar", command=self.toggle_auto, state="disabled")
        self.btn_auto.pack(side="left", padx=5)
        
        ttk.Button(control_frame, text="Reiniciar", command=self.reset).pack(side="left", padx=5)
        
        # --- Main Content ---
        content_frame = ttk.Frame(self.root)
        content_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Left: Memory
        mem_frame = ttk.LabelFrame(content_frame, text="Memoria Principal (Particiones Fijas)", padding=5)
        mem_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        cols = ("ID Part", "Inicio", "Tamaño", "Proceso", "Frag. Interna")
        self.tree_mem = ttk.Treeview(mem_frame, columns=cols, show="headings", height=10)
        for col in cols:
            self.tree_mem.heading(col, text=col)
            self.tree_mem.column(col, width=80, anchor="center")
        self.tree_mem.pack(fill="both", expand=True)
        
        # Center: CPU & Info
        center_frame = ttk.Frame(content_frame)
        center_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        # CPU Box
        cpu_frame = ttk.LabelFrame(center_frame, text="CPU - Ejecución", padding=10)
        cpu_frame.pack(fill="x", pady=5)
        
        self.lbl_clock = ttk.Label(cpu_frame, text="Reloj: 0", font=("Arial", 14, "bold"))
        self.lbl_clock.pack()

        self.lbl_multiprog = ttk.Label(cpu_frame, text="Grado Multiprog: 0/5", font=("Arial", 10))
        self.lbl_multiprog.pack()
        
        self.lbl_cpu_proc = ttk.Label(cpu_frame, text="Proceso: Ninguno", font=("Arial", 12), foreground="blue")
        self.lbl_cpu_proc.pack(pady=5)
        
        self.prog_cpu = ttk.Progressbar(cpu_frame, orient="horizontal", length=200, mode="determinate")
        self.prog_cpu.pack(pady=5)
        
        # Log
        log_frame = ttk.LabelFrame(center_frame, text="Log de Eventos", padding=5)
        log_frame.pack(fill="both", expand=True, pady=5)
        
        self.txt_log = tk.Text(log_frame, height=10, width=40, state="disabled", font=("Consolas", 9))
        self.txt_log.pack(fill="both", expand=True)
        
        # Right: Queues
        queues_frame = ttk.Frame(content_frame)
        queues_frame.pack(side="right", fill="both", expand=True, padx=5)
        
        self.lst_new = self._create_queue_box(queues_frame, "Cola de Nuevos")
        self.lst_ready = self._create_queue_box(queues_frame, "Cola de Listos (Memoria)")
        self.lst_suspended = self._create_queue_box(queues_frame, "Cola de Listos/Suspendidos (Disco)")
        self.lst_terminated = self._create_queue_box(queues_frame, "Cola de Terminados")

    def _create_queue_box(self, parent, title):
        frame = ttk.LabelFrame(parent, text=title, padding=5)
        frame.pack(fill="both", expand=True, pady=2)
        lst = tk.Listbox(frame, height=5)
        lst.pack(fill="both", expand=True)
        return lst

    def load_csv(self):
        filepath = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not filepath:
            return
            
        self.reset()
        if self.sim.cargar_procesos(filepath):
            self.lbl_file.config(text=filepath.split("/")[-1])
            self.btn_next.config(state="normal")
            self.btn_auto.config(state="normal")
            self.update_ui()
            self.log_message(f"Archivo cargado: {filepath}")
        else:
            messagebox.showerror("Error", "No se pudo cargar el archivo.")

    def next_step(self):
        if self.sim.simulacion_terminada():
            self.finish_simulation()
            return

        self.sim.paso()
        self.update_ui()
        
        if self.sim.simulacion_terminada():
            self.finish_simulation()

    def toggle_auto(self):
        if self.auto_running:
            self.auto_running = False
            self.btn_auto.config(text="Auto-Ejecutar")
            self.btn_next.config(state="normal")
        else:
            self.auto_running = True
            self.btn_auto.config(text="Pausar")
            self.btn_next.config(state="disabled")
            self.run_auto()

    def run_auto(self):
        if self.auto_running and not self.sim.simulacion_terminada():
            self.next_step()
            self.root.after(self.delay, self.run_auto)

    def reset(self):
        self.auto_running = False
        self.sim = simulador.Simulador()
        self.lbl_file.config(text="Ningún archivo cargado")
        self.btn_next.config(state="disabled")
        self.btn_auto.config(state="disabled", text="Auto-Ejecutar")
        self.txt_log.config(state="normal")
        self.txt_log.delete(1.0, tk.END)
        self.txt_log.config(state="disabled")
        self.update_ui()

    def update_ui(self):
        # Clock
        self.lbl_clock.config(text=f"Reloj: {self.sim.reloj}")
        
        # Multiprogramming
        grado = self.sim.grado_multiprogramacion()
        self.lbl_multiprog.config(text=f"Grado Multiprog: {grado}/5")
        
        # Memory Tree
        for item in self.tree_mem.get_children():
            self.tree_mem.delete(item)
            
        for p in self.sim.memoria.particiones:
            proc_txt = f"P{p.id_proceso}" if p.id_proceso is not None else "Libre"
            frag_txt = f"{p.fragmentacion} KB" if p.id_proceso is not None else "-"
            self.tree_mem.insert("", "end", values=(p.id, p.dir_inicio, f"{p.tamano} KB", proc_txt, frag_txt))
            
        # CPU
        if self.sim.proceso_ejecutando:
            p = self.sim.proceso_ejecutando
            status_text = f"Proceso: {p.id}"
            if p.estado == "Terminado":
                status_text += " (Terminando...)"
                self.lbl_cpu_proc.config(foreground="red")
            else:
                status_text += f" (Restante: {p.tiempo_restante})"
                self.lbl_cpu_proc.config(foreground="blue")
            
            self.lbl_cpu_proc.config(text=status_text)
            self.prog_cpu.config(value=0) 
        else:
            self.lbl_cpu_proc.config(text="Proceso: Ninguno", foreground="black")
        
        # Queues
        self._update_listbox(self.lst_new, self.sim.cola_nuevos)
        self._update_listbox(self.lst_ready, self.sim.cola_listos)
        self._update_listbox(self.lst_suspended, self.sim.cola_suspendidos)
        self._update_listbox(self.lst_terminated, self.sim.cola_terminados)
        
        # Log
        self.txt_log.config(state="normal")
        # Add only new log lines? For simplicity, we can just append the last few if we tracked index,
        # but clearing and re-adding is expensive. 
        # Better: Simulator log is a list. We can keep a pointer in MainApp.
        # For now, let's just show the last message from sim log if it exists.
        # Actually, let's just grab the whole log from sim and put it in text widget? 
        # No, that's inefficient. Let's just append the latest lines.
        # We will implement a simple diff or just clear/redraw for this prototype size.
        self.txt_log.delete(1.0, tk.END)
        for line in self.sim.log:
            self.txt_log.insert(tk.END, line + "\n")
        self.txt_log.see(tk.END)
        self.txt_log.config(state="disabled")

    def _update_listbox(self, listbox, queue):
        listbox.delete(0, tk.END)
        for p in queue:
            listbox.insert(tk.END, f"ID:{p.id} | Tam:{p.tamano} | TR:{p.tiempo_restante}")

    def log_message(self, msg):
        self.txt_log.config(state="normal")
        self.txt_log.insert(tk.END, msg + "\n")
        self.txt_log.see(tk.END)
        self.txt_log.config(state="disabled")

    def finish_simulation(self):
        self.auto_running = False
        self.btn_auto.config(text="Auto-Ejecutar")
        self.btn_next.config(state="disabled")
        
        stats = self.sim.obtener_estadisticas()
        if stats:
            msg = f"Simulación Finalizada.\n\n" \
                  f"Promedio Retorno: {stats['prom_retorno']:.2f}\n" \
                  f"Promedio Espera: {stats['prom_espera']:.2f}\n" \
                  f"Rendimiento: {stats['rendimiento']:.4f} trabajos/t"
            messagebox.showinfo("Resultados", msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = AplicacionPrincipal(root)
    root.mainloop()
