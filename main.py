from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from datetime import datetime

# Importamos los componentes de nuestros otros archivos
import models
import schemas
from database import engine, Base, get_db

app = FastAPI(
    title="API de Pagos y Vencimientos (V2 - Pro)",
    description="API profesional con Base de Datos (SQLite) y endpoints CRUD.",
    version="v2"
)

# --- Evento de Inicio: Crear la tabla en la BD ---
@app.on_event("startup")
async def startup():
    """Crea las tablas de la BD al iniciar la API (si no existen)"""
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)

# --- ENDPOINT 1: Subir Datos en JSON (Crear Pago) ---
@app.post("/api/v1/payments/", response_model=schemas.PagoResponse, status_code=status.HTTP_201_CREATED)
async def crear_pago(
    pago: schemas.PagoCreate, 
    db: AsyncSession = Depends(get_db)
):
    """
    Crea un nuevo registro de pago en la BD con estado 'SOLVENTE'.
    """
    # --- MODIFICACIÓN AQUÍ ---
    # Asignamos 'SOLVENTE' como estado inicial
    db_pago = models.Pago(**pago.dict(), status="SOLVENTE")
    
    # Añadir a la sesión y guardar en la BD
    db.add(db_pago)
    await db.commit()
    await db.refresh(db_pago)
    return db_pago

# --- ENDPOINT 2: Consultar Pagos por Cédula (Leer) ---
@app.get("/api/v1/payments/{cedula}", response_model=List[schemas.PagoResponse])
async def consultar_pagos_por_cedula(
    cedula: str, 
    db: AsyncSession = Depends(get_db)
):
    """
    Consulta la BD y devuelve TODOS los pagos asociados a una cédula.
    """
    # Limpieza de la cédula
    cedula_limpia = str(cedula).strip().replace(' ', '').replace('-', '').upper()

    # Consulta a la base de datos
    query = select(models.Pago).where(models.Pago.cedula_usuario == cedula_limpia)
    result = await db.execute(query)
    pagos_usuario = result.scalars().all()

    if not pagos_usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontraron pagos asociados a la cédula {cedula}."
        )
    return pagos_usuario

# --- ENDPOINT 3: Procesar un Pago (Actualizar) ---
@app.post("/api/v1/payments/{payment_id}/process", response_model=schemas.ResultadoPago)
async def ejecutar_pago(
    payment_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Actualiza el estatus de un pago de 'SOLVENTE' a 'PAGADO'.
    """
    # 1. Buscar el pago en la BD
    query = select(models.Pago).where(models.Pago.payment_id == payment_id)
    result = await db.execute(query)
    db_pago = result.scalars().first()

    if not db_pago:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pago no encontrado."
        )

    # --- MODIFICACIÓN AQUÍ ---
    # Verificamos si el estado es "SOLVENTE"
    if db_pago.status != "SOLVENTE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            # Mensaje de error actualizado
            detail="Este pago ya fue procesado o no está solvente."
        )
        
    # 2. Actualizar el estatus
    db_pago.status = "PAGADO"
    await db.commit()
    await db.refresh(db_pago)

    # 3. Devolver la confirmación
    return schemas.ResultadoPago(
        transaction_id=f"TX-{payment_id}-{int(datetime.now().timestamp())}",
        payment_id=payment_id,
        paid_date=datetime.now().isoformat()
    )