import pandas as pd
import pyodbc
import logging

class CargadorBaseDatos:
    def __init__(self, cadena_conexion: str, logger: logging.Logger):
        self.cadena_conexion = cadena_conexion
        self.logger = logger

    def obtener_conexion(self):
        try:
            conexion = pyodbc.connect(self.cadena_conexion)
            return conexion
        except pyodbc.Error as e:
            self.logger.error(f"Error al conectar con la base de datos: {e}")
            raise

    def cargar_dataframe(self, nombre_tabla: str, df: pd.DataFrame, truncar_tabla: bool = False):
        if df.empty:
            self.logger.warning(f"No hay datos para cargar en [{nombre_tabla}]. DataFrame vacío.")
            return

        columnas = ",".join([f"[{col}]" for col in df.columns])
        placeholders = ",".join(["?"] * len(df.columns))
        consulta_insert = f"INSERT INTO [{nombre_tabla}] ({columnas}) VALUES ({placeholders})"

        self.logger.info(f"Iniciando carga de {len(df)} registros en la tabla [{nombre_tabla}]")

        try:
            with self.obtener_conexion() as conexion:
                cursor = conexion.cursor()
                cursor.fast_executemany = True

                if truncar_tabla:
                    self.logger.info(f"Limpiando la tabla [{nombre_tabla}] antes de la carga")
                    cursor.execute(
                        f"IF OBJECT_ID('{nombre_tabla}', 'U') IS NOT NULL DELETE FROM [{nombre_tabla}]"
                    )

                registros = list(df.itertuples(index=False, name=None))
                cursor.executemany(consulta_insert, registros)
                conexion.commit()

                self.logger.info(f"Se cargaron correctamente {len(registros)} registros en [{nombre_tabla}]")

        except pyodbc.Error as e:
            self.logger.error(f"Error de base de datos al cargar [{nombre_tabla}]: {e}")
            raise

        except Exception as e:
            self.logger.error(f"Error inesperado durante la carga en [{nombre_tabla}]: {e}")
            raise