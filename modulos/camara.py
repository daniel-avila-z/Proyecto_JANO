import cv2
from config import URL_STREAM


class GestorCamara:

  def __init__(self):
    """Inicializa la captura de video utilizando la URL de la cámara Axis."""
    self.cap = cv2.VideoCapture(URL_STREAM)

  def obtener_fotograma(self):
    """Lee un fotograma de la cámara, aplica la rotación de 180° requerida

    por la posición física del equipo y lo redimensiona.
    """
    if self.cap and self.cap.isOpened():
      ret, frame = self.cap.read()
      if ret:
        # Corrección de orientación para la cámara Axis
        frame = cv2.rotate(frame, cv2.ROTATE_180)
        frame = cv2.resize(frame, (640, 480))
        return True, frame
    return False, None

  def liberar(self):
    """Libera el flujo de video al cerrar la aplicación."""
    if self.cap and self.cap.isOpened():
      self.cap.release()