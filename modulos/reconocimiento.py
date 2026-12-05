import os
import cv2
from config import CARPETA_EMPLEADOS, CASCADE_PATH


class MotorReconocimiento:

  def __init__(self, base_datos_info_ref):
    self.face_cascade = cv2.CascadeClassifier(CASCADE_PATH)
    self.base_datos_info = base_datos_info_ref
    self.empleados_db = {}
    
    # Creamos el reconocedor LBPH nativo de OpenCV
    self.recognizer = cv2.face.LBPHFaceRecognizer_create()
    self.cargar_empleados_carpeta()

  def buscar_info_empleado(self, nombre_limpio):
    for nombre_reg, info in self.base_datos_info.items():
      if (
          nombre_reg.lower().replace("é", "e").replace("á", "a")
          == nombre_limpio.lower().replace("é", "e").replace("á", "a")
      ):
        return info
    return {"cedula": "V-99.999.999", "departamento": "Personal Autorizado"}


  def cargar_empleados_carpeta(self):
    """Escanea la carpeta 'Empleados/', entrando a las subcarpetas por cédula

    para cargar todas las fotos de cada trabajador de forma recursiva.
    """
    orb = cv2.ORB_create()
    self.empleados_db.clear()

    if os.path.exists(CARPETA_EMPLEADOS):
      # os.walk recorre la carpeta principal y todas sus subcarpetas (cédulas)
      for root, dirs, files in os.walk(CARPETA_EMPLEADOS):
        for archivo in files:
          if archivo.lower().endswith((".png", ".jpg", ".jpeg")):
            nombre_base = archivo.rsplit(".", 1)[0]
            for num in range(20):
              nombre_base = nombre_base.replace(f"_{num}", "")
            nombre_limpio = nombre_base.replace("_", " ").title()

            # Si el nombre del archivo es muy corto, toma el nombre de la carpeta de la cédula
            if not nombre_limpio or len(nombre_limpio) <= 2:
              nombre_limpio = os.path.basename(root).replace("_", " ").title()

            ruta_img = os.path.join(root, archivo)
            img_ref = cv2.imread(ruta_img, cv2.IMREAD_GRAYSCALE)

            if img_ref is not None:
              face_ref = img_ref
              rostros_ref = self.face_cascade.detectMultiScale(
                  img_ref, scaleFactor=1.1, minNeighbors=3, minSize=(20, 20)
              )
              if len(rostros_ref) > 0:
                rx, ry, rw, rh = rostros_ref[0]
                face_ref = img_ref[ry : ry + rh, rx : ry + rw]

              kp, des = orb.detectAndCompute(face_ref, None)
              if des is not None:
                info = self.buscar_info_empleado(nombre_limpio)

                if nombre_limpio not in self.empleados_db:
                  self.empleados_db[nombre_limpio] = {
                      "cedula": info["cedula"],
                      "departamento": info["departamento"],
                      "descriptors": [],
                  }
                self.empleados_db[nombre_limpio]["descriptors"].append(des)

  def identificar_rostro(self, gris_frame, rostros):
    """Reconoce el rostro usando el modelo entrenado de OpenCV."""
    if not hasattr(self, 'mapping_nombres') or not self.mapping_nombres:
      return None

    for x, y, w, h in rostros:
      face_crop = gris_frame[y : y + h, x : x + w]
      try:
        face_resized = cv2.resize(face_crop, (200, 200))
        label_id, confianza = self.recognizer.predict(face_resized)

        # En LBPH, una confianza menor a 75-80 indica una coincidencia fuerte
        if confianza < 75 and label_id in self.mapping_nombres:
          nombre = self.mapping_nombres[label_id]
          info = self.empleados_db[nombre]
          return {
              "nombre": nombre,
              "cedula": info["cedula"],
              "departamento": info["departamento"],
              "confianza": round(confianza, 2),
          }
      except Exception:
        pass

    return None