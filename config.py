import os
import cv2

URL_STREAM = (
    "http://root:Tecno@169.254.45.45/axis-cgi/mjpg/video.cgi?resolution=704x480&fps=15"
)

# Rutas de carpetas
CARPETA_RESPALDO = "respaldo_asistencia"
CARPETA_EMPLEADOS = "Empleados"
CARPETA_CREDENCIALES = "credenciales"
DB_JSON = os.path.join(CARPETA_CREDENCIALES, "empleados_db.json")

# Clasificador Haar Cascade seguro
CASCADE_PATH = os.path.join(
    cv2.__path__[0], "data", "haarcascade_frontalface_default.xml"
)