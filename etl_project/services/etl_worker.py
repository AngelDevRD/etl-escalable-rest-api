import pandas as pd
import logging
import os
import time

from extractors.csv_extractor import ExtractorCsv
from extractors.api_extractor import ExtractorApi
from extractors.database_extractor import ExtractorBaseDatos
from database.db_loader import CargadorBaseDatos

class ETLWorker:
    def __init__(self, config: dict, logger: logging.Logger):
        self.config = config
        self.logger = logger
        db_conf = self.config["database"]
        self.connection_string = (
            f"Driver={db_conf['driver']};"
            f"Server={db_conf['server']};"
            f"Database={db_conf['database_name']};"
            f"Trusted_Connection={db_conf['trusted_connection']};"
        )
        self.source_dir = self.config["paths"]["source_dir"]
        self.staging_dir = self.config["paths"]["staging_dir"]
        os.makedirs(self.staging_dir, exist_ok=True)

    def _guardar_en_staging(self, df: pd.DataFrame, nombre_archivo: str):
        if not df.empty:
            ruta_archivo = os.path.join(self.staging_dir, nombre_archivo)
            df.to_csv(ruta_archivo, index=False)
            self.logger.info(f"{len(df)} registros guardados en staging: {ruta_archivo}")

    def run(self):
        inicio_tiempo = time.perf_counter()
        self.logger.info("========= INICIO PROCESO ETL =========")
        try:
            self.logger.info("Fase de extracción iniciada")

            extractor_clientes = ExtractorCsv(
                os.path.join(self.source_dir, "customers.csv"), self.logger
            )
            df_clientes = extractor_clientes.extraer()
            self._guardar_en_staging(df_clientes, "customers_staging.csv")

            extractor_ordenes = ExtractorCsv(
                os.path.join(self.source_dir, "orders.csv"), self.logger
            )
            df_ordenes = extractor_ordenes.extraer()
            self._guardar_en_staging(df_ordenes, "orders_staging.csv")

            extractor_detalles = ExtractorCsv(
                os.path.join(self.source_dir, "order_details.csv"), self.logger
            )
            df_detalles = extractor_detalles.extraer()
            self._guardar_en_staging(df_detalles, "order_details_staging.csv")

            totales_orden = df_detalles.groupby("OrderID")["TotalPrice"].sum().reset_index()
            totales_orden.rename(columns={"TotalPrice": "TotalAmount"}, inplace=True)
            df_ordenes = df_ordenes.merge(totales_orden, on="OrderID", how="left")
            
            if "Status" in df_ordenes.columns:
                df_ordenes = df_ordenes.drop(columns=["Status"])
                
            df_ordenes["TotalAmount"] = df_ordenes["TotalAmount"].fillna(0)
            
            if "TotalPrice" in df_detalles.columns:
                df_detalles.rename(columns={"TotalPrice": "UnitPrice"}, inplace=True)
            
            self._guardar_en_staging(df_ordenes, "orders_transformed_staging.csv")

            extractor_productos = ExtractorCsv(
                os.path.join(self.source_dir, "products.csv"), self.logger
            )
            df_productos = extractor_productos.extraer()
            self._guardar_en_staging(df_productos, "products_source_staging.csv")

            extractor_api = ExtractorApi(
                self.config["api"]["products_url"], self.logger
            )
            df_api_productos = extractor_api.extraer()
            
            df_api_productos = df_api_productos.rename(columns={
                "title": "Title",
                "ProductName": "Title",
                "price": "Price",
                "category": "Category",
                "brand": "Brand",
                "stock": "Stock",
                "rating": "Rating"
            })

            columnas_finales = ["Title", "Price", "Category", "Brand", "Stock", "Rating"]
            columnas_disponibles = [c for c in columnas_finales if c in df_api_productos.columns]
            df_api_productos = df_api_productos[columnas_disponibles]

            self._guardar_en_staging(df_api_productos, "api_products_staging.csv")

            try:
                extractor_bd = ExtractorBaseDatos(
                    self.connection_string,
                    "SELECT 'Base de Datos Online' AS Estado",
                    self.logger
                )
                df_estado = extractor_bd.extraer()
                self._guardar_en_staging(df_estado, "db_status.csv")
            except Exception as e:
                self.logger.warning(f"No se pudo consultar la base de datos: {e}")

            self.logger.info("Fase de carga iniciada")
            cargador_bd = CargadorBaseDatos(self.connection_string, self.logger)

            self.logger.info("Limpiando tablas en orden inverso de dependencias...")
            with cargador_bd.obtener_conexion() as conexion:
                cursor = conexion.cursor()
                cursor.execute("DELETE FROM [OrderDetails]")
                cursor.execute("DELETE FROM [Orders]")
                cursor.execute("DELETE FROM [Customers]")
                cursor.execute("DELETE FROM [Products]")
                cursor.execute("DELETE FROM [ProductsExternal]")
                conexion.commit()
            
            self.logger.info("Comenzando carga de registros...")
            cargador_bd.cargar_dataframe("Customers", df_clientes, truncar_tabla=False)
            cargador_bd.cargar_dataframe("Products", df_productos, truncar_tabla=False)
            cargador_bd.cargar_dataframe("Orders", df_ordenes, truncar_tabla=False)
            cargador_bd.cargar_dataframe("OrderDetails", df_detalles, truncar_tabla=False)
            cargador_bd.cargar_dataframe("ProductsExternal", df_api_productos, truncar_tabla=False)

            self.logger.info("Carga de datos completada correctamente")

        except Exception as e:
            self.logger.error(f"Error en el proceso ETL: {e}")

        finally:
            fin_tiempo = time.perf_counter()
            self.logger.info(
                f"Tiempo total de ejecución ETL: {fin_tiempo - inicio_tiempo:.2f} segundos"
            )
            self.logger.info("========= FIN PROCESO ETL =========")