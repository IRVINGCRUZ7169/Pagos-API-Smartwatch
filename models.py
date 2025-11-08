from sqlalchemy import Column, String, Float, Integer
from database import Base # Importamos la Base del archivo anterior

class Pago(Base):
    __tablename__ = "pagos"

    # Definimos las columnas (reemplazo del Excel)
    id = Column(Integer, primary_key=True, index=True)
    cedula_usuario = Column(String, index=True, nullable=False)
    payment_id = Column(String, unique=True, index=True)
    description = Column(String)
    plan = Column(String)
    amount = Column(Float)
    currency = Column(String)
    due_date = Column(String)
    status = Column(String, default="SOLVENTE")