from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import pandas as pd
import pyodbc
import os
import json

app = FastAPI(title="ETL Dashboard API")

# Cargar configuración para la base de datos
try:
    with open("config/config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
        db_conf = config["database"]
        conexion_str = (
            f"Driver={db_conf['driver']};"
            f"Server={db_conf['server']};"
            f"Database={db_conf['database_name']};"
            f"Trusted_Connection={db_conf['trusted_connection']};"
        )
except:
    conexion_str = None

# API de Productos (Simulada para el Extractor)
csv_productos = os.path.join("data", "source", "products.csv")
if os.path.exists(csv_productos):
    df_prods = pd.read_csv(csv_productos)
else:
    df_prods = pd.DataFrame()

@app.get("/products")
def get_products():
    return df_prods.to_dict(orient="records") if not df_prods.empty else []

# Endpoints para el Dashboard
@app.get("/api/stats")
def get_stats():
    if not conexion_str:
        return {"error": "Configuración de base de datos no encontrada"}
    
    try:
        with pyodbc.connect(conexion_str) as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM Customers")
            total_clientes = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM Products")
            total_productos = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM Orders")
            total_ordenes = cursor.fetchone()[0]
            
            cursor.execute("SELECT SUM(TotalAmount) FROM Orders")
            ingresos_totales = cursor.fetchone()[0] or 0
            
            # Datos para gráfico: Ventas por categoría
            query_grafico = """
                SELECT p.Category, SUM(od.Quantity * od.UnitPrice) as Total
                FROM OrderDetails od
                JOIN Products p ON od.ProductID = p.ProductID
                GROUP BY p.Category
            """
            cursor.execute(query_grafico)
            ventas_categoria = [{"categoria": r[0], "total": float(r[1])} for r in cursor.fetchall()]

            return {
                "clientes": total_clientes,
                "productos": total_productos,
                "ordenes": total_ordenes,
                "ingresos": round(ingresos_totales, 2),
                "grafico": ventas_categoria
            }
    except Exception as e:
        return {"error": str(e)}

@app.get("/", response_class=HTMLResponse)
def root():
    return FileResponse("static/index.html")

# Servir archivos estáticos si existen
if not os.path.exists("static"):
    os.makedirs("static")
