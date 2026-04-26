# etl-escalable-rest-api

## Descripción
Pipeline ETL escalable que extrae datos desde una API REST externa, los transforma y los carga en SQL Server. Diseñado para ser extensible con nuevas fuentes de datos y capas de transformación.

## Funcionalidades
- Extracción de datos desde endpoints REST
- Transformación y normalización de datos
- Carga en SQL Server con manejo de errores
- Script SQL incluido para creación de esquemas

## Tecnologías utilizadas
- **Lenguaje:** Python 3
- **Librerías:** requests, pandas, sqlalchemy
- **Base de datos:** SQL Server
- **Herramientas:** pyodbc

## Cómo ejecutar el proyecto

### Requisitos previos
- Python 3.8+
- SQL Server configurado

### Instalación
```bash
pip install -r requirements.txt
```

### Configuración de base de datos
```bash
# Ejecutar SQLQuery1.sql en SQL Server Management Studio
```

### Ejecución
```bash
python etl_project/main.py
```

## Estructura del proyecto
```
etl-escalable-rest-api/
├── etl_project/
│   ├── api.py      # Conexión y extracción desde API REST
│   └── main.py     # Orquestador del pipeline
├── SQLQuery1.sql   # Script de creación de tablas
└── requirements.txt
```

## Notas adicionales
- Posible mejora: añadir reintentos automáticos en fallos de API
- Posible mejora: soporte para paginación de resultados
