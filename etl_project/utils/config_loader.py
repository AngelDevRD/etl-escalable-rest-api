import json
import os

class CargadorConfiguracion:
    @staticmethod
    def cargar_config(archivo_config: str = "config/config.json") -> dict:
        if not os.path.exists(archivo_config):
            raise FileNotFoundError(f"Archivo de configuración {archivo_config} no encontrado.")
        
        with open(archivo_config, "r", encoding="utf-8") as f:
            return json.load(f)
