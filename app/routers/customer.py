from app.database import get_session
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List

from app.models import Customer, CustomerCreate, CustomerRead, CustomerUpdate, subscriptionStatus

customer_router=APIRouter()

#Trae toda la lista de los cliente
@customer_router.get(
    "/",
    response_model=List[CustomerRead],
    summary="Ver lista de Customers",
    description="Ver lista de Customers",
) 
def list_customers(
    limit:int=Query(10, ge=1),
    offset:int=Query(0,ge=0),
    session:Session=Depends(get_session)
):
    customers=session.exec(select(Customer).offset(offset).limit(limit)).all()
    return customers


#crear un cliente 
@customer_router.post(
    "/",
    response_model=CustomerRead,
    status_code= status.HTTP_201_CREATED,
    summary="Crear nuevo servidor",
) 
def create_customer(customer:CustomerCreate,session:Session=Depends(get_session) ):
    existing=session.exec(select(Customer).where(Customer.email==customer.email)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email ya registrado")
    db_customer = Customer(**customer.model_dump())
    
    session.add(db_customer)
    try:
        session.commit()
        session.refresh(db_customer)
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=404, detail="No se pudo agregar el customer")
    return db_customer


#traer cliente por Id
@customer_router.get(
    "/{id_customer}",
    response_model=CustomerRead,
    summary="Traer custom por id",
    description="Ver custom por id",
)
def get_customer(id_customer:int, session:Session=Depends(get_session)):
    db_customer=session.get(Customer, id_customer)
    if not db_customer:
        raise HTTPException(status_code=404, detail="Custom no encontrado")
    return db_customer
 

 #modificaciones  en parte de un cliente
@customer_router.patch(
    "/{customer_id}",
    response_model=CustomerRead,
    summary="Actualizar customer"
) 
def update_customer(
    customer_id:int,
    customer_data:CustomerUpdate, 
    session:Session=Depends(get_session)):
    
    db_customer=session.get(Customer, customer_id)
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer no encontrado")
    
    update_data=customer_data.model_dump(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(db_customer, key, value)
    session.add(db_customer)
    try:
        session.commit()
        session.refresh(db_customer)
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=404, detail="Error al actualizar el custom")
    return db_customer

#eliminacion de cliente por ID 
@customer_router.delete(
    "/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    
)
def delete_customer(customer_id:int, session:Session=Depends(get_session)):
    db_customer=session.get(Customer, customer_id)
    if not db_customer:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    
    active_subs=any(sub.status==subscriptionStatus.acitve for sub in db_customer.subscriptions)
    if active_subs:
        raise HTTPException(status_code=404, detail="No se puede eliminar cliente con subscripciones")
    
    session.delete(db_customer)
    session.commit()
    #return Response(status_code=204)