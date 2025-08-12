from app.database import get_session
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from fastapi import APIRouter, HTTPException, status, Depends,Query
from typing import List
from datetime import datetime
from app.models import CustomerPlanBase, CustomerPlan, CustomerPlanCreate, CustomerPlanRead, CustomerPlanUpdate, subscriptionStatus
from app.models import SubscriptionStatus

customerPlan_route=APIRouter()

#trae los datos de los planes de los usuarios y su ID 
@customerPlan_route.get(
    "/",
    response_model=List[CustomerPlanRead],
    summary="Listar Plan de servicios",
    description="Listar plan de servicios"
)
def list_customerPlan(
    limit:int=Query(10, ge=1),
    offset:int=Query(0,ge=0),
    session:Session=Depends(get_session)):
    customerPlans=session.exec(select(CustomerPlan).offset(offset).limit(limit)).all()
    return customerPlans

#
@customerPlan_route.post(
    "/",
    response_model=CustomerPlanRead,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo plan de servicio",
    description="Crear nuevo plan de servicio"
)
def create_customerPlan(data: CustomerPlanCreate, session: Session = Depends(get_session)):
    # Validar si ya existe una suscripción activa para el cliente y el plan
    existing_sub = session.exec(select(CustomerPlan).where(
        CustomerPlan.customer_id == data.customer_id,
        CustomerPlan.plan_id == data.plan_id,
        CustomerPlan.status == SubscriptionStatus.active
    )).first()
    
    if existing_sub:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El cliente ya tiene una suscripción activa a este plan.")
    
    new_sub = CustomerPlan(
        customer_id=data.customer_id,
        plan_id=data.plan_id,
        status=SubscriptionStatus.active,
    )
    session.add(new_sub)
    try:
        session.commit()
        session.refresh(new_sub)
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Error al agregar el plan de servicio, verifique que el cliente y el plan existan.")
    return new_sub


@customerPlan_route.get(
    "/{customer_id}",
    response_model=List[CustomerPlanRead],
    summary="Extraer planes de servicio por ID de cliente",
    description="Extraer servicios de plan por ID de cliente"
)
def get_customerPlan(customer_id: int, session: Session = Depends(get_session)):
    db_customerPlan = session.exec(select(CustomerPlan).where(CustomerPlan.customer_id == customer_id)).all()
    # Si no se encuentran planes, se devuelve una lista vacía [].
    # El status 200 OK es apropiado ya que la consulta se ejecutó con éxito.
    return db_customerPlan

##Cancelar subscripcion
@customerPlan_route.patch(
    "/{id_customPlan}/cancel",
    response_model=CustomerPlanRead,
    summary="Cancelar subscripcion",
)
def cancel_sub(id_customPlan:int,session:Session=Depends(get_session)):
    db_sub=session.get(CustomerPlan,id_customPlan)
    if not db_sub:
        raise HTTPException(status_code=404, detail="Subscripcion no encontrada")
    if db_sub.status==subscriptionStatus.cancelled:
        raise HTTPException(status_code=409, detail="Suscripcion ya cancelada")
    db_sub.status=subscriptionStatus.cancelled
    session.add(db_sub)
    try:
        session.commit()
        session.refresh(db_sub)
    except IntegrityError:
        raise HTTPException(status_code=404, detail="Error al cancelar la subscripcion")
    return db_sub


@customerPlan_route.patch(
    "/{id_customPlan}",
    response_model=CustomerPlanRead,
    summary="Actualizar el custom plan",
)
def update_customerPlan(id_customPlan:int,customerPlan_data:CustomerPlanUpdate,session:Session=Depends(get_session) ):
    db_customplan=session.get(CustomerPlan, id_customPlan)
    if not db_customplan:
        raise HTTPException(status_code=404, detail="CustomPlan no encontrado")
    update_data=customerPlan_data.model_dump(exclude=True)
    for key, value in update_data.items():
        setattr(db_customplan, key, value)
    session.add(db_customplan)
    try:
        session.commit()
        session.refresh(db_customplan)
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=404, detail="Error al actualizar el customPlan")
    return db_customplan