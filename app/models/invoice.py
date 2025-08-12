from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime

class InvoiceBase(SQLModel):
    pdf_url:str 
    issue_date: datetime=Field(default_factory=datetime.utcnow)
    descripcion:str
    amount: float # ¡Nuevo campo para el monto de la factura!
    
class Invoice(InvoiceBase, table=True):
    id:Optional[int]=Field(primary_key=True, default=None)
    transaction_id: int=Field(foreign_key="transaction.id", unique=True)
    
    transaction:Optional["Transaction"]=Relationship(back_populates="invoice")
 
class InvoiceCreate(InvoiceBase):
    pass

class InvoiceRead(InvoiceBase):
    id:int
    
class InvoiceUpdate(SQLModel):
    pdf_url:str|None
    transaction:int|None
    descripcion: str | None
    amount: float | None