from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship,select
from pydantic import EmailStr, field_validator
from app.database import engine, Session

class CustomerBase(SQLModel):
    name: str=Field(index=True)
    email:EmailStr=Field(unique=True, index=True)
    phone:int
    
   
    
class Customer(CustomerBase, table=True):
    id: int|None=Field(default=None, primary_key=True)
    subscriptions: List["CustomerPlan"]=Relationship(back_populates="customer")
    
class CustomerCreate(CustomerBase):
    pass

class CustomerRead(CustomerBase):
    id:int
    
class CustomerUpdate(SQLModel):
    name:Optional[str]=None
    email:EmailStr|None
    telefono:int|None