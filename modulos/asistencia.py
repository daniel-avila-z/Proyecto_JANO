from datetime import datetime
import os
from config import CARPETA_RESPALDO


class GestorAsistencia:

  def __init__(self):
    """Asegura que la carpeta de respaldos CSV exista en el sistema."""
    if not os.path.exists(CARPETA_RESPALDO):
      os.makedirs(CARPETA_RESPALDO)

  def registrar_movimiento(self, empleado_detectado, tipo_movimiento):
    """Registra la entrada o salida del empleado detectado,

    guardando los datos en un archivo CSV diario dentro de la carpeta
    correspondiente.
    """
    if not empleado_detectado:
      return False, "Error: Ningún empleado detectado para registrar."

    tiempo_registro = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    fecha_actual = datetime.now().strftime("%Y-%m-%d")

    nombre = empleado_detectado["nombre"]
    cedula = empleado_detectado["cedula"]
    depto = empleado_detectado["departamento"]

    # Ruta del archivo CSV diario
    archivo_csv = os.path.join(
        CARPETA_RESPALDO, f"asistencia_{fecha_actual}.csv"
    )
    archivo_existe = os.path.exists(archivo_csv)

    try:
      with open(archivo_csv, "a", encoding="utf-8") as f:
        # Si el archivo es nuevo, escribimos la cabecera institucional
        if not archivo_existe:
          f.write("Fecha_Hora,Tipo,Nombre,Cedula,Departamento\n")
        f.write(
            f"{tiempo_registro},{tipo_movimiento},{nombre},{cedula},{depto}\n"
        )

      mensaje_exito = (
          f"¡{tipo_movimiento} registrada!\n{nombre}"
          f" ({cedula})\n{tiempo_registro}"
      )
      print(
          f"[ASISTENCIA] {tipo_movimiento} guardada - {nombre} -"
          f" {tiempo_registro}"
      )
      return True, mensaje_exito

    except Exception as e:
      error_msg = f"Error al guardar el respaldo CSV: {e}"
      print(f"[ERROR] {error_msg}")
      return False, error_msg