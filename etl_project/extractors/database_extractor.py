import pandas as pd
import pyodbc
import logging
import warnings

class ExtractorBaseDatos:
    def __init__(self, cadena_conexion: str, consulta: str, logger: logging.Logger):
        self.cadena_conexion = cadena_conexion
        self.consulta = consulta
        self.logger = logger

    def extraer(self) -> pd.DataFrame:
        self.logger.info(f"Iniciando extracción desde la base de datos.")
        self.logger.info(f"Consulta ejecutada: {self.consulta}")

        try:
            with pyodbc.connect(self.cadena_conexion) as conexion:
                with warnings.catch_warnings():
                    warnings.filterwarnings("ignore", category=UserWarning)
                    df = pd.read_sql(self.consulta, conexion)

                if df.empty:
                    self.logger.warning("La consulta no devolvió registros.")
                else:
                    self.logger.info(f"Extracción completada: {len(df)} registros obtenidos.")

                return df

        except pyodbc.Error as e:
            self.logger.error(f"Error de base de datos durante la extracción: {e}")
            raise

        except Exception as e:
            self.logger.error(f"Error inesperado al extraer datos de la base de datos: {e}")
            raise