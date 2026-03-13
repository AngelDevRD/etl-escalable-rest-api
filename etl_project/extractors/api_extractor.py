import pandas as pd
import requests
import logging

class ExtractorApi:
    def __init__(self, url_api: str, logger: logging.Logger):
        self.url_api = url_api
        self.logger = logger

    def extraer(self) -> pd.DataFrame:
        self.logger.info(f"Iniciando extracción desde la API: {self.url_api}")

        try:
            respuesta = requests.get(self.url_api, timeout=10)
            respuesta.raise_for_status()

            datos = respuesta.json()

            if isinstance(datos, dict) and "products" in datos:
                productos = datos["products"]
            else:
                productos = datos

            df = pd.DataFrame(productos)

            if df.empty:
                self.logger.warning("La API no devolvió datos.")
                return df

            self.logger.info(f"Extracción completada: {len(df)} registros obtenidos desde la API")

            return df

        except requests.exceptions.Timeout:
            self.logger.error("La solicitud a la API excedió el tiempo límite.")
            raise

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error al consultar la API {self.url_api}: {e}")
            raise

        except Exception as e:
            self.logger.error(f"Error inesperado procesando datos de la API: {e}")
            raise