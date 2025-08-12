from app.database import get_session
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy import extract

from fastapi import APIRouter, HTTPException, status, Depends,Query
from typing import List

from app.models import Transaction, CustomerPlan, TransactionCreate, TransactionRead, TransactionUpdate, SubscriptionStatus, Invoice
transaction_route=APIRouter()

@transaction_route.get(
    "/",
    response_model=List[TransactionRead],
    summary="Extraer lista de transacciones",
    description="Listar transacciones",
)
def list_transactions(
    limit:int=Query(10, ge=1),
    offset:int=Query(0,ge=0), 
    session:Session=Depends(get_session)):
    
    transactions=session.exec(select(Transaction).offset(offset).limit(limit)).all()
    return transactions

#####Crear nueva transaccion####

@transaction_route.post(
    "/",
    response_model=TransactionRead,
    status_code=status.HTTP_201_CREATED,
    summary="Agregar transacción",
)
def create_transaction(transaction: TransactionCreate, session: Session = Depends(get_session)):
    # Validar que la suscripción exista y esté activa
    customerplan = session.get(CustomerPlan, transaction.subscription_id)
    if not customerplan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Suscripción no encontrada.")
    
    if customerplan.status != SubscriptionStatus.active:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="La suscripción no está activa.")
    
    # Validar que no haya transacciones duplicadas en el mismo mes y año
    year = transaction.transaction_date.year
    month = transaction.transaction_date.month
    
    existing = session.exec(
        select(Transaction).where(Transaction.subscription_id == transaction.subscription_id)
        .where(extract("year", Transaction.transaction_date) == year)
        .where(extract("month", Transaction.transaction_date) == month)
    ).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe una transacción para esta suscripción en este mes.")
    
    try:
        # Crear la transacción
        db_transaction = Transaction(**transaction.model_dump())    
        session.add(db_transaction)
        session.flush() # Importante para obtener el ID de la transacción antes de guardar
        
        # Obtener los datos del cliente y el plan
        plan = customerplan.plan
        customer = customerplan.customer
        
        descripcion = f"Factura de: {customer.name} por el plan: {plan.name}"
        
        # Crear la factura automáticamente
        invoice = Invoice(
            transaction_id=db_transaction.id,
            pdf_url=f"/invoices/{db_transaction.id}.pdf",
            descripcion=descripcion,
            amount=db_transaction.amount # Asegúrate de que tu modelo Invoice tenga este campo
        )
        
        session.add(invoice)
        session.commit()
        session.refresh(db_transaction)
    
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Error de integridad, la suscripción no existe o ya tiene una factura.")
        
    return db_transaction
###Extraer transaccion por id
@transaction_route.get(
    "/{id_transaction}",
    response_model=TransactionRead,
    summary="Extraer transaccion por id",
    description="Extraer trabsacion por id"
)
def get_transaction(id_transaction:int, session:Session=Depends(get_session)):
    db_transaction=session.get(Transaction, id_transaction)
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaccion  no encontrada")
    return db_transaction

@transaction_route.patch(
    "/{id_transaction}",
    response_model=TransactionRead,
    summary="Actualizar transaccion"
)
def update_path(id_transaction:int, data_transaction:TransactionUpdate, session:Session=Depends(get_session)):
    db_transaction=session.get(Transaction, id_transaction)
    
    if not db_transaction:
        raise HTTPException(status_code=404, detail="No se encontro la transaccion")
    
    update_data=data_transaction.model_dump(exclude=True)
    
    for key, value in update_data.items():
        setattr(db_transaction, key, value)
    session.add()
    try:
        session.commit()
        session.refresh(db_transaction)
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=404, detail="Error al actualizar la transaccion")
    return db_transaction