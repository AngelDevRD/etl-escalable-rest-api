import pandas as pd
import os
import logging

class ExtractorCsv:
    def __init__(self, ruta_archivo: str, logger: logging.Logger):
        self.ruta_archivo = ruta_archivo
        self.logger = logger

    def extraer(self) -> pd.DataFrame:
        self.logger.info(f"Iniciando extracción desde CSV: {self.ruta_archivo}")

        try:
            if not os.path.exists(self.ruta_archivo):
                raise FileNotFoundError(f"No se encontró el archivo CSV: {self.ruta_archivo}")

            df = pd.read_csv(self.ruta_archivo)

            if df.empty:
                self.logger.warning(f"El archivo {self.ruta_archivo} no contiene datos.")
            else:
                self.logger.info(f"Extracción completada: {len(df)} registros obtenidos.")

            return df

        except FileNotFoundError as e:
            self.logger.error(e)
            raise

        except pd.errors.EmptyDataError:
            self.logger.error(f"El archivo CSV está vacío: {self.ruta_archivo}")
            raise

        except Exception as e:
            self.logger.error(f"Error inesperado leyendo el CSV {self.ruta_archivo}: {e}")
            raise