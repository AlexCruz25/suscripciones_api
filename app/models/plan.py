from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship

class PlanBase(SQLModel):
    name:str=Field(unique=True, index=True)
    price:float
    description: str # ¡Nuevo campo!

class Plan(PlanBase, table=True):
    id:Optional[int]=Field(default=None, index=True, primary_key=True)
    subscriptions:List["CustomerPlan"]=Relationship(back_populates="plan")
    
class PlanCreate(PlanBase):
    pass 

class PlanRead(PlanBase):
    id:int

class PlanUpdate(SQLModel):
    name:str|None
    price:float|None
    description: str | None # ¡Nuevo campo!
    