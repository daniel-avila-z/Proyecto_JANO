from datetime import datetime
import os
import cv2
import tkinter as tk
from tkinter import messagebox
from config import CARPETA_EMPLEADOS


class VentanaRegistroGuiado:

  def __init__(
      self,
      parent,
      cap,
      face_cascade,
      base_datos_info,
      callback_guardar_json,
      callback_recargar_db,
  ):
    self.top = tk.Toplevel(parent)
    self.top.title("Proyecto JANO - Registro Guiado de Personal")
    self.top.geometry("600x520")
    self.top.config(bg="#1e1e1e")
    self.top.grab_set()  # Ventana modal

    self.cap = cap
    self.face_cascade = face_cascade
    self.base_datos_info = base_datos_info
    self.callback_guardar_json = callback_guardar_json
    self.callback_recargar_db = callback_recargar_db

    # Lista de fases de captura guiada con sus instrucciones
    self.fases = [
        {"porcentaje": 20, "instruccion": "Mira al FRENTE (Posición base)"},
        {"porcentaje": 40, "instruccion": "Gira ligeramente a la IZQUIERDA"},
        {"porcentaje": 60, "instruccion": "Gira ligeramente a la DERECHA"},
        {"porcentaje": 80, "instruccion": "Inclina la cara levemente ARRIBA"},
        {"porcentaje": 100, "instruccion": "Inclina la cara levemente ABAJO"},
    ]
    self.fase_actual = 0
    self.fotografias_capturadas = []

    # --- COMPONENTES DE LA INTERFAZ ---
    titulo = tk.Label(
        self.top,
        text="ASISTENTE DE CAPTURA GUIADA",
        font=("Arial", 16, "bold"),
        bg="#1e1e1e",
        fg="#00ffcc",
    )
    titulo.pack(pady=15)

    # Campos de Texto para Cédula, Nombre y Departamento
    form_frame = tk.Frame(self.top, bg="#1e1e1e")
    form_frame.pack(pady=10)

    tk.Label(
        form_frame,
        text="Cédula:",
        bg="#1e1e1e",
        fg="white",
        font=("Arial", 11),
    ).grid(row=0, column=0, padx=5, sticky="w")
    self.entry_cedula = tk.Entry(form_frame, font=("Arial", 11), width=15)
    self.entry_cedula.grid(row=0, column=1, padx=5)

    tk.Label(
        form_frame,
        text="Nombre Completo:",
        bg="#1e1e1e",
        fg="white",
        font=("Arial", 11),
    ).grid(row=0, column=2, padx=5, sticky="w")
    self.entry_nombre = tk.Entry(form_frame, font=("Arial", 11), width=18)
    self.entry_nombre.grid(row=0, column=3, padx=5)

    tk.Label(
        form_frame,
        text="Departamento:",
        bg="#1e1e1e",
        fg="white",
        font=("Arial", 11),
    ).grid(row=1, column=0, padx=5, pady=10, sticky="w")
    self.entry_depto = tk.Entry(form_frame, font=("Arial", 11), width=15)
    self.entry_depto.grid(row=1, column=1, padx=5, pady=10)

    # Indicador de Instrucción Dinámica para el Personal de Seguridad
    self.lbl_instruccion = tk.Label(
        self.top,
        text=(
            "Llene los datos y pulse 'Iniciar Registro' para comenzar la guía."
        ),
        font=("Arial", 13, "bold"),
        bg="#1e1e1e",
        fg="yellow",
        wraplength=550,
        justify="center",
    )
    self.lbl_instruccion.pack(pady=25)

    self.lbl_progreso = tk.Label(
        self.top,
        text="Progreso: 0%",
        font=("Arial", 12),
        bg="#1e1e1e",
        fg="#00ffcc",
    )
    self.lbl_progreso.pack(pady=5)

    # Botón Único de Control (Cambia dinámicamente según la fase)
    self.btn_accion = tk.Button(
        self.top,
        text="Iniciar Registro",
        font=("Arial", 13, "bold"),
        bg="#00ffcc",
        fg="#1e1e1e",
        padx=15,
        pady=8,
        command=self.gestionar_accion,
    )
    self.btn_accion.pack(pady=25)

  def gestionar_accion(self):
    if self.fase_actual == 0 and self.btn_accion["text"] == "Iniciar Registro":
      cedula = self.entry_cedula.get().strip()
      nombre = self.entry_nombre.get().strip()
      depto = self.entry_depto.get().strip()

      if not cedula or not nombre or not depto:
        messagebox.showerror(
            "Error",
            "Debe llenar la Cédula, Nombre y Departamento antes de iniciar.",
        )
        return

      # Bloquear campos una vez iniciado el proceso
      self.entry_cedula.config(state=tk.DISABLED)
      self.entry_nombre.config(state=tk.DISABLED)
      self.entry_depto.config(state=tk.DISABLED)

      self.fotografias_capturadas = []
      self.actualizar_instruccion_fase()
    else:
      # El personal decide cuándo tomar la foto de la fase actual
      self.capturar_foto_actual()

  def actualizar_instruccion_fase(self):
    if self.fase_actual < len(self.fases):
      fase = self.fases[self.fase_actual]
      self.lbl_instruccion.config(
          text=(
              f"Instrucción para el empleado:\n👉 {fase['instruccion']}\n\n(Acomode"
              " al empleado y presione el botón)"
          ),
          fg="orange",
      )
      self.lbl_progreso.config(text=f"Progreso: {fase['porcentaje']}%")
      self.btn_accion.config(
          text=f"📸 Tomar Foto ({self.fase_actual + 1}/5)",
          bg="#28a745",
          fg="white",
      )
    else:
      self.finalizar_registro()

  def capturar_foto_actual(self):
    ret, frame = self.cap.read()
    if not ret or frame is None:
      messagebox.showerror(
          "Error", "No se pudo conectar con la cámara. Intente de nuevo."
      )
      return

    frame = cv2.flip(frame, 1)
    gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detectamos usando la versión en grises (para ubicar el rostro)
    rostros = self.face_cascade.detectMultiScale(
        gris, scaleFactor=1.05, minNeighbors=3, minSize=(30, 30)
    )

    if len(rostros) > 0:
      x, y, w, h = rostros[0]
      # Guardamos el recorte a COLOR del frame original
      foto_a_guardar = frame[y : y + h, x : x + w]
    else:
      # Respaldo a color si el rostro no se encuadró automáticamente
      foto_a_guardar = frame

    self.fotografias_capturadas.append(foto_a_guardar)

    # Avanzar a la siguiente fase de inmediato por orden del operador
    self.fase_actual += 1
    self.actualizar_instruccion_fase()

  def finalizar_registro(self):
    cedula = self.entry_cedula.get().strip()
    nombre = self.entry_nombre.get().strip()
    depto = self.entry_depto.get().strip()

    # Crear carpeta del empleado
    dir_empleado = os.path.join(CARPETA_EMPLEADOS, cedula)
    if not os.path.exists(dir_empleado):
      os.makedirs(dir_empleado)

    # Guardar las imágenes capturadas a color
    for i, foto in enumerate(self.fotografias_capturadas):
      ruta_foto = os.path.join(dir_empleado, f"img_{i+1}.jpg")
      cv2.imwrite(ruta_foto, foto)

    # Actualizar base de datos JSON
    self.base_datos_info[cedula] = {
        "nombre": nombre,
        "departamento": depto,
        "ruta_carpeta": dir_empleado,
    }
    self.callback_guardar_json()
    self.callback_recargar_db()

    messagebox.showinfo(
        "Éxito", f"Registro guiado completado con éxito para {nombre}."
    )
    self.top.destroy()









# import os
# import time
# import tkinter as tk
# import cv2
# from config import CARPETA_EMPLEADOS


# class VentanaRegistroGuiado:

#   def __init__(self, parent, cap, face_cascade, base_datos_info, callback_guardar_json, callback_recargar_db):
#     self.parent = parent
#     self.cap = cap
#     self.face_cascade = face_cascade
#     self.base_datos_info = base_datos_info
#     self.guardar_json = callback_guardar_json
#     self.recargar_db = callback_recargar_db

#     self.ven_reg = tk.Toplevel(self.parent)
#     self.ven_reg.title("Asistente de Registro Biométrico - JANO")
#     self.ven_reg.geometry("450x540")
#     self.ven_reg.config(bg="#2d2d2d")

#     self.crear_widgets()

#   def crear_widgets(self):
#     tk.Label(
#         self.ven_reg,
#         text="ASISTENTE DE REGISTRO FACIAL",
#         font=("Arial", 14, "bold"),
#         bg="#2d2d2d",
#         fg="#00ffcc",
#     ).pack(pady=15)

#     tk.Label(
#         self.ven_reg,
#         text="Nombre y Apellido:",
#         font=("Arial", 10),
#         bg="#2d2d2d",
#         fg="white",
#     ).pack(anchor="w", padx=30)
#     self.entry_nombre = tk.Entry(self.ven_reg, font=("Arial", 11), width=35)
#     self.entry_nombre.pack(padx=30, pady=5)

#     tk.Label(
#         self.ven_reg,
#         text="Cédula (ej. V-12.345.678):",
#         font=("Arial", 10),
#         bg="#2d2d2d",
#         fg="white",
#     ).pack(anchor="w", padx=30)
#     self.entry_cedula = tk.Entry(self.ven_reg, font=("Arial", 11), width=35)
#     self.entry_cedula.pack(padx=30, pady=5)

#     tk.Label(
#         self.ven_reg,
#         text="Departamento:",
#         font=("Arial", 10),
#         bg="#2d2d2d",
#         fg="white",
#     ).pack(anchor="w", padx=30)
#     self.entry_depto = tk.Entry(self.ven_reg, font=("Arial", 11), width=35)
#     self.entry_depto.pack(padx=30, pady=5)

#     self.lbl_instruccion = tk.Label(
#         self.ven_reg,
#         text="Estado: Listo para iniciar escaneo",
#         font=("Arial", 11, "bold"),
#         bg="#2d2d2d",
#         fg="yellow",
#     )
#     self.lbl_instruccion.pack(pady=15)

#     self.lbl_progreso = tk.Label(
#         self.ven_reg,
#         text="Progreso: 0% [          ]",
#         font=("Courier", 12, "bold"),
#         bg="#2d2d2d",
#         fg="#00ffcc",
#     )
#     self.lbl_progreso.pack(pady=5)

#     self.btn_capturar = tk.Button(
#         self.ven_reg,
#         text="INICIAR CAPTURA GUIADA",
#         font=("Arial", 11, "bold"),
#         bg="#28a745",
#         fg="white",
#         command=self.iniciar_captura_guiada,
#     )
#     self.btn_capturar.pack(pady=20)

#   def iniciar_captura_guiada(self):
#     nombre = self.entry_nombre.get().strip()
#     cedula = self.entry_cedula.get().strip()
#     depto = self.entry_depto.get().strip()

#     if not nombre or not cedula or not depto:
#       self.lbl_instruccion.config(text="¡Error! Complete todos los campos.", fg="red")
#       return

#     self.base_datos_info[nombre] = {"cedula": cedula, "departamento": depto}
#     self.guardar_json()
#     nombre_archivo_base = nombre.replace(" ", "_")

#     fases = [
#         ("1/5 - Mira al FRENTE", 20),
#         ("2/5 - Gira a la IZQUIERDA", 40),
#         ("3/5 - Gira a la DERECHA", 60),
#         ("4/5 - Inclina hacia ARRIBA", 80),
#         ("5/5 - Inclina hacia ABAJO", 100),
#     ]

#     for i in range(5, 0, -1):
#       self.lbl_instruccion.config(text=f"Prepárese... Iniciando en {i}s", fg="orange")
#       self.ven_reg.update()
#       time.sleep(1)

#     capturadas = 0
#     for texto_fase, porcentaje in fases:
#       self.lbl_instruccion.config(text=texto_fase, fg="#00ffcc")
#       barra = "█" * (porcentaje // 10) + " " * (10 - (porcentaje // 10))
#       self.lbl_progreso.config(text=f"Progreso: {porcentaje}% [{barra}]")
#       self.ven_reg.update()

#       tiempo_inicio_fase = time.time()
#       capturado_en_fase = False

#       while time.time() - tiempo_inicio_fase < 4.0:
#         tiempo_restante = round(4.0 - (time.time() - tiempo_inicio_fase), 1)
#         self.lbl_instruccion.config(text=f"{texto_fase} ({tiempo_restante}s)", fg="#00ffcc")
#         self.ven_reg.update()

#         ret, frame = self.cap.read()
#         if ret:
#           frame = cv2.rotate(frame, cv2.ROTATE_180)
#           gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
#           rostros = self.face_cascade.detectMultiScale(gris, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50))

#           if len(rostros) > 0 and not capturado_en_fase:
#             x, y, w, h = rostros[0]
#             rostro_img = frame[y : y + h, x : x + w]
#             ruta_foto = os.path.join(CARPETA_EMPLEADOS, f"{nombre_archivo_base}_{capturadas+1}.jpg")
#             cv2.imwrite(ruta_foto, rostro_img)
#             capturadas += 1
#             capturado_en_fase = True

#         time.sleep(0.05)

#     self.recargar_db()
#     self.lbl_instruccion.config(text="¡Registro Biométrico Exitoso!", fg="#28a745")
#     self.lbl_progreso.config(text="Progreso: 100% [██████████]")
#     self.ven_reg.after(2000, self.ven_reg.destroy)