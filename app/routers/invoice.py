from app.database import get_session
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from fastapi import APIRouter, HTTPException, status, Depends,Query
from typing import List

from app.models import Invoice, InvoiceRead, InvoiceBase,InvoiceCreate, InvoiceUpdate

invoice_route=APIRouter()

@invoice_route.get(
    "/",
    response_model=List[InvoiceRead],
    summary="Listar facturas ",
    description="Listar facturas",
)
def list_invoice(
    limit:int=Query(10, ge=1),
    offset:int=Query(0,ge=0), 
    session:Session=Depends(get_session)):
    invoices=session.exec(select(Invoice).offset(offset).limit(limit)).all()
    return invoices

@invoice_route.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=InvoiceRead,
    summary="Agregar factura",
    description="Agregar factura",
)
def create_invoice(invoice:InvoiceCreate, session:Session=Depends(get_session)):
    db_invoice=Invoice(**invoice.model_dump())
    session.add(db_invoice)
    try:
        session.commit()
        session.refresh(db_invoice)
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=404, detail="Error al crear la factura")
    return db_invoice

@invoice_route.get(
    "/transaction/{transaction_id}",
    response_model=InvoiceRead,
    summary="Traer factura por id",
    description="Traer factura por id"
)
def get_invoice(transaction_id:int, session:Session=Depends(get_session)):
    transaction=select(Invoice).where(Invoice.transaction_id==transaction_id)
    db_invoice=session.exec(transaction).first()
    if not db_invoice:
        raise HTTPException(status_code=404, detail="Factura no encontrada")
    return db_invoice

@invoice_route.patch(
    "/{id_invoice}",
    response_model=InvoiceRead,
    summary="Actualizar factura"
)
def update_invoice(id_invoice:int, data_invoice:InvoiceUpdate, session:Session=Depends(get_session)):
    db_invoice=session.get(Invoice,id_invoice)
    if not db_invoice:
        raise HTTPException(status_code=404, detail="Factura no encontrada")
    
    data_update=data_invoice.model_dump(exclude_unset=True)
    
    for key, value in data_update.items():
        setattr(db_invoice, key, value)
    session.add()
    try: 
        session.commit()
        session.refresh(db_invoice)
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=404, detail="Error al actualizar factura")
    

@invoice_route.get(
    "/{invoice_id}", # ¡Nuevo endpoint para buscar por ID de factura!
    response_model=InvoiceRead,
    summary="Traer factura por su ID",
    description="Traer factura por su ID"
)
def get_invoice_by_id(invoice_id: int, session: Session = Depends(get_session)):
    db_invoice = session.get(Invoice, invoice_id)
    if not db_invoice:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Factura no encontrada")
    return db_invoice