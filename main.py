from datetime import datetime
import json
import os
import tkinter as tk
from PIL import Image, ImageTk
import cv2

# Importaciones de módulos propios
from config import CARPETA_CREDENCIALES, CARPETA_EMPLEADOS, DB_JSON, CASCADE_PATH
from modulos.camara import GestorCamara
from modulos.reconocimiento import MotorReconocimiento
from modulos.asistencia import GestorAsistencia
from ui.panel_control import PanelControl
from ui.ventana_registro import VentanaRegistroGuiado


class AppJano:

  def __init__(self, root):
    self.root = root
    self.root.title("Proyecto JANO - Control de Asistencia VEN 911")
    self.root.geometry("1024x720")
    self.root.config(bg="#1e1e1e")

    # Base de datos institucional de información (Cédulas y Departamentos)
    self.base_datos_info = {}
    self.cargar_base_datos_json()

    # Inicializar componentes modulares
    self.gestor_camara = GestorCamara()
    self.motor_reconocimiento = MotorReconocimiento(self.base_datos_info)
    self.gestor_asistencia = GestorAsistencia()
    self.face_cascade = cv2.CascadeClassifier(CASCADE_PATH)

    self.empleado_detectado = None
    self.ultimo_nombre_detectado = "Esperando rostro..."
    self.contador_estabilidad = 0
    self.UMBRAL_ESTABILIDAD = 8  # Estabilidad anti-parpadeo

    # --- INTERFAZ GRÁFICA ---
    titulo = tk.Label(
        root,
        text="PROYECTO JANO - CONTROL DE ACCESO",
        font=("Arial", 18, "bold"),
        bg="#1e1e1e",
        fg="#00ffcc",
    )
    titulo.pack(pady=10)

    main_frame = tk.Frame(root, bg="#1e1e1e")
    main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

    # Panel de Video
    self.video_label = tk.Label(main_frame, bg="black")
    self.video_label.grid(row=0, column=0, padx=10, pady=10)

    # Panel de Control y Botones (Módulo ui/panel_control.py)
    self.panel_ctrl = PanelControl(
        main_frame,
        comando_entrada=lambda: self.registrar_asistencia("ENTRADA"),
        comando_salida=lambda: self.registrar_asistencia("SALIDA"),
        comando_registro=self.abrir_ventana_registro,
    )
    self.panel_ctrl.frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

    self.actualizar_reloj()
    self.actualizar_video()

  def cargar_base_datos_json(self):
    if not os.path.exists(CARPETA_CREDENCIALES):
      os.makedirs(CARPETA_CREDENCIALES)
    if os.path.exists(DB_JSON):
      try:
        with open(DB_JSON, "r", encoding="utf-8") as f:
          self.base_datos_info = json.load(f)
      except Exception as e:
        print(f"[ERROR] No se pudo cargar la BD JSON: {e}")

  def guardar_base_datos_json(self):
    try:
      with open(DB_JSON, "w", encoding="utf-8") as f:
        json.dump(self.base_datos_info, f, ensure_ascii=False, indent=4)
    except Exception as e:
      print(f"[ERROR] No se pudo guardar la BD JSON: {e}")

  def recargar_base_datos(self):
    """Recarga los rostros y la memoria tras un nuevo registro guiado."""
    self.motor_reconocimiento.cargar_empleados_carpeta()

  def abrir_ventana_registro(self):
    """Abre el asistente visual de captura multi-ángulo."""
    VentanaRegistroGuiado(
        parent=self.root,
        cap=self.gestor_camara.cap,
        face_cascade=self.face_cascade,
        base_datos_info=self.base_datos_info,
        callback_guardar_json=self.guardar_base_datos_json,
        callback_recargar_db=self.recargar_base_datos,
    )

  def actualizar_reloj(self):
    ahora = datetime.now().strftime("%Y-%m-%d | Hora: %H:%M:%S")
    self.panel_ctrl.lbl_tiempo.config(text=ahora)
    self.root.after(1000, self.actualizar_reloj)

  def actualizar_video(self):
    ret, frame = self.gestor_camara.obtener_fotograma()
    if ret:
      gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
      rostros = self.face_cascade.detectMultiScale(
          gris, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50)
      )

      if len(rostros) > 0:
        # Llamar al motor de reconocimiento modular
        resultado = self.motor_reconocimiento.identificar_rostro(gris, rostros)

        if resultado:
          nombre = resultado["nombre"]
          cedula = resultado["cedula"]
          depto = resultado["departamento"]

          # Sistema de Estabilización Temporal (Anti-parpadeo)
          if nombre == self.ultimo_nombre_detectado:
            self.contador_estabilidad += 1
          else:
            self.ultimo_nombre_detectado = nombre
            self.contador_estabilidad = 1

          if self.contador_estabilidad >= self.UMBRAL_ESTABILIDAD:
            self.empleado_detectado = resultado
            x, y, w, h = rostros[0]
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(
                frame,
                nombre,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2,
            )
            self.panel_ctrl.actualizar_datos(nombre, cedula, depto)
        else:
          self.contador_estabilidad = 0
          self.empleado_detectado = None
          for x, y, w, h in rostros:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
            cv2.putText(
                frame,
                "No reconocido",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 0, 255),
                2,
            )
          self.panel_ctrl.limpiar_datos("No reconocido")
      else:
        self.contador_estabilidad = 0
        self.empleado_detectado = None
        self.panel_ctrl.limpiar_datos("Esperando rostro...")

      # Renderizar video en la interfaz Tkinter
      frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
      img = Image.fromarray(frame_rgb)
      imgtk = ImageTk.PhotoImage(image=img)
      self.video_label.imgtk = imgtk
      self.video_label.config(image=imgtk)

    self.root.after(15, self.actualizar_video)

  def registrar_asistencia(self, tipo_movimiento):
    exito, mensaje = self.gestor_asistencia.registrar_movimiento(
        self.empleado_detectado, tipo_movimiento
    )
    if exito:
      self.panel_ctrl.lbl_estado.config(text=mensaje, fg="#00ffcc")
    else:
      self.panel_ctrl.lbl_estado.config(text=mensaje, fg="red")

  def __del__(self):
    self.gestor_camara.liberar()


if __name__ == "__main__":
  root = tk.Tk()
  app = AppJano(root)
  root.mainloop()