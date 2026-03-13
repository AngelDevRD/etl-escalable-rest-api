import sys
from utils.config_loader import CargadorConfiguracion
from utils.logger import configurar_logger
from services.etl_worker import ETLWorker

def main():
    logger = configurar_logger()
    logger.info("Iniciando Servicio ETL...")

    try:
        configuracion = CargadorConfiguracion.cargar_config()
        trabajador = ETLWorker(configuracion, logger)
        trabajador.run()
        
    except FileNotFoundError as e:
        logger.error(f"Error de configuración: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error crítico del servicio: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
