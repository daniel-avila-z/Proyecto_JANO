import tkinter as tk


class PanelControl:

  def __init__(self, parent, comando_entrada, comando_salida, comando_registro):
    self.frame = tk.Frame(parent, bg="#2d2d2d", relief=tk.RAISED, bd=2)

    tk.Label(
        self.frame,
        text="DATOS DEL PERSONAL DETECTADO",
        font=("Arial", 12, "bold"),
        bg="#2d2d2d",
        fg="white",
    ).pack(pady=15)

    self.lbl_nombre = tk.Label(
        self.frame,
        text="Nombre: Esperando rostro...",
        font=("Arial", 11),
        bg="#2d2d2d",
        fg="#00ffcc",
        anchor="w",
    )
    self.lbl_nombre.pack(fill=tk.X, padx=20, pady=5)

    self.lbl_cedula = tk.Label(
        self.frame,
        text="Cédula: ---",
        font=("Arial", 11),
        bg="#2d2d2d",
        fg="white",
        anchor="w",
    )
    self.lbl_cedula.pack(fill=tk.X, padx=20, pady=5)

    self.lbl_depto = tk.Label(
        self.frame,
        text="Departamento: ---",
        font=("Arial", 11),
        bg="#2d2d2d",
        fg="white",
        anchor="w",
    )
    self.lbl_depto.pack(fill=tk.X, padx=20, pady=5)

    self.lbl_tiempo = tk.Label(
        self.frame,
        text="",
        font=("Arial", 10),
        bg="#2d2d2d",
        fg="#aaaaaa",
    )
    self.lbl_tiempo.pack(pady=10)

    tk.Label(
        self.frame,
        text="--- CONFIRMACIÓN DE SEGURIDAD ---",
        font=("Arial", 10, "bold"),
        bg="#2d2d2d",
        fg="#ffcc00",
    ).pack(pady=5)

    btn_entrada = tk.Button(
        self.frame,
        text="REGISTRAR ENTRADA",
        font=("Arial", 11, "bold"),
        bg="#28a745",
        fg="white",
        height=2,
        command=comando_entrada,
    )
    btn_entrada.pack(fill=tk.X, padx=20, pady=5)

    btn_salida = tk.Button(
        self.frame,
        text="REGISTRAR SALIDA",
        font=("Arial", 11, "bold"),
        bg="#dc3545",
        fg="white",
        height=2,
        command=comando_salida,
    )
    btn_salida.pack(fill=tk.X, padx=20, pady=5)

    btn_registrar_usuario = tk.Button(
        self.frame,
        text="REGISTRAR NUEVO USUARIO",
        font=("Arial", 11, "bold"),
        bg="#17a2b8",
        fg="white",
        height=2,
        command=comando_registro,
    )
    btn_registrar_usuario.pack(fill=tk.X, padx=20, pady=10)

    self.lbl_estado = tk.Label(
        self.frame, text="", font=("Arial", 9), bg="#2d2d2d", fg="yellow"
    )
    self.lbl_estado.pack(pady=5)

  def actualizar_datos(self, nombre, cedula, depto):
    self.lbl_nombre.config(text=f"Nombre: {nombre}")
    self.lbl_cedula.config(text=f"Cédula: {cedula}")
    self.lbl_depto.config(text=f"Departamento: {depto}")

  def limpiar_datos(self, texto_espera="Esperando rostro..."):
    self.lbl_nombre.config(text=f"Nombre: {texto_espera}")
    self.lbl_cedula.config(text="Cédula: ---")
    self.lbl_depto.config(text="Departamento: ---")