from app.database import get_session
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from fastapi import APIRouter, HTTPException, status, Depends,Query
from typing import List

from app.models import Plan, PlanBase, PlanCreate, PlanRead, PlanUpdate

plan_router=APIRouter()

@plan_router.get(
    "/",
    response_model=List[PlanRead],
    description="Mostrar lista de planes",
    summary="mostrar lista de planes"
)
def list_plan(
    limit:int=Query(10, ge=1),
    offset:int=Query(0,ge=0), 
    session:Session=Depends(get_session)
    ):
    plans=session.exec(select(Plan).offset(offset).limit(limit)).all()
    return plans
@plan_router.post(
    "/",
    response_model=PlanRead,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo plan",
    description="Crear nuevo plan"
)
def create_plan(plan: PlanCreate, session: Session = Depends(get_session)):
    # Valida explícitamente la unicidad para retornar un 409
    existing_plan = session.exec(select(Plan).where(Plan.name == plan.name)).first()
    if existing_plan:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe un plan con este nombre.")

    db_plan = Plan(**plan.model_dump())
    session.add(db_plan)
    session.commit()
    session.refresh(db_plan)
    return db_plan



@plan_router.get(
    "/{id_plan}",
    response_model=PlanRead,
    summary="Traer plan por id",
    description="Traer plan por id",
)
def get_plan(id_plan:int, session:Session=Depends(get_session)):
    db_plan=session.get(Plan, id_plan)
    if not db_plan:
        raise HTTPException(status_code=404, detail="Plan no encontrado")
    return db_plan

@plan_router.patch(
    "/{id_plan}",
    response_model=PlanRead,
    summary="Actualizar plan"
)
def update_plan(id_plan:int, plan_date:PlanUpdate, session:Session=Depends(get_session)):
    db_plan=session.get(Plan, id_plan)
    if not db_plan:
        raise HTTPException(status_code=404, detail="No se encontro el plan")
    update_data=plan_date.model_dump(exclude=True)
    for key, value in update_data.items():
        setattr(db_plan, key, value)
    session.add()
    try:
        session.commit()
        session.refresh(db_plan)
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=404, detail="Error al actualizar el plan")
    return db_plan

@plan_router.delete(
    "/{id_plan}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar plan",
    description="Eliminar plan"
)
def delete_plan(id_plan: int, session: Session = Depends(get_session)):
    db_plan = session.get(Plan, id_plan)
    if not db_plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan no encontrado")

    # Verifica si el plan tiene suscripciones activas
    if any(sub.status == SubscriptionStatus.active for sub in db_plan.subscriptions):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede eliminar un plan con suscripciones activas."
        )

    session.delete(db_plan)
    session.commit()
    return
