"""
API FastAPI para consultar informe_cartera en Oracle 19c
"""

import os
from contextlib import asynccontextmanager
from typing import List

import oracledb
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

# ------------------------------------------------------------------
# Configuración de conexión (usa variables de entorno si existen,
# si no, cae en los valores dados)
# ------------------------------------------------------------------
DB_USER = os.getenv("DB_USER", "minotauro")
DB_PASSWORD = os.getenv("DB_PASSWORD", ".Sapiencia2019#")
DB_HOST = os.getenv("DB_HOST", "104.198.246.56")
DB_PORT = os.getenv("DB_PORT", "1521")
DB_SID = os.getenv("DB_SID", "sid")

# DSN usando SID (no service_name)
DSN = oracledb.makedsn(DB_HOST, DB_PORT, sid=DB_SID)

pool: oracledb.ConnectionPool | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global pool
    # Modo "thin" (puro Python, no requiere Instant Client)
    pool = oracledb.create_pool(
        user=DB_USER,
        password=DB_PASSWORD,
        dsn=DSN,
        min=1,
        max=5,
        increment=1,
    )
    yield
    if pool:
        pool.close()


app = FastAPI(title="API Informe Cartera", lifespan=lifespan)

QUERY = """
SELECT
    NRO_OBLIGACION   AS "numero_obligacion",
    NOMBRE           AS "nombre",
    IDENTIFICACION   AS "identificacion",
    TOTALVENCIDO     AS "saldo_vencido",
    VLRCUOTA         AS "saldo_vigente",
    CAPITALPORPAGAR  AS "saldo_por_pagar",
    SALDOTOTALDEUDA  AS "saldo_deuda"
FROM informe_cartera
WHERE identificacion = :identificacion
"""


class RegistroCartera(BaseModel):
    numero_obligacion: int | None = None
    nombre: str | None = None
    identificacion: str | None = None
    saldo_vencido: float | None = None
    saldo_vigente: float | None = None
    saldo_por_pagar: float | None = None
    saldo_deuda: float | None = None


@app.get("/api/v1/informe-cartera", response_model=List[RegistroCartera])
def get_informe_cartera(
    identificacion: str = Query(
        min_length=1,
        description="Número de identificación a consultar (obligatorio)",
    )
):
    if pool is None:
        raise HTTPException(status_code=500, detail="Pool de conexiones no inicializado")

    try:
        with pool.acquire() as connection:
            with connection.cursor() as cursor:
                cursor.execute(QUERY, identificacion=identificacion)
                columns = [col[0].lower() for col in cursor.description]
                rows = cursor.fetchall()
                resultados = [dict(zip(columns, row)) for row in rows]
    except oracledb.DatabaseError as e:
        raise HTTPException(status_code=500, detail=f"Error de base de datos: {e}")

    if not resultados:
        raise HTTPException(status_code=404, detail="No se encontraron registros")

    return resultados


@app.get("/health")
def health():
    return {"status": "ok"}
