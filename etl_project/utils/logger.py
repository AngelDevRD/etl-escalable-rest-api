import logging
import os

def configurar_logger(archivo_log: str = "logs/etl.log") -> logging.Logger:
    dir_log = os.path.dirname(archivo_log)
    if dir_log and not os.path.exists(dir_log):
        os.makedirs(dir_log, exist_ok=True)

    logger = logging.getLogger("ETL_Worker")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        formato = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

        manejador_archivo = logging.FileHandler(archivo_log, encoding='utf-8')
        manejador_archivo.setFormatter(formato)
        logger.addHandler(manejador_archivo)

        manejador_consola = logging.StreamHandler()
        manejador_consola.setFormatter(formato)
        logger.addHandler(manejador_consola)

    return logger
