from pydantic import BaseModel
from typing import Optional

# Schema para la CREACIÓN de un pago (lo que "subes" en JSON)
# No incluimos 'id' (la BD lo genera) ni 'status' (tiene default)
class PagoCreate(BaseModel):
    cedula_usuario: str
    payment_id: str
    description: str
    plan: str
    amount: float
    currency: str
    due_date: str

# Schema para la RESPUESTA (lo que la API devuelve)
# Incluye el 'id' y el 'status'
class PagoResponse(PagoCreate):
    id: int
    status: str

    class Config:
        orm_mode = True # Permite a Pydantic leer desde el modelo SQLAlchemy

# Schema para el resultado de un pago (igual que antes)
class ResultadoPago(BaseModel):
    transaction_id: str
    payment_id: str
    status: str = "COMPLETADO"
    paid_date: str