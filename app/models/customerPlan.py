from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship,DateTime
from datetime import datetime
from app.models.subscriptionStatus import SubscriptionStatus

class CustomerPlanBase(SQLModel):
    status:SubscriptionStatus
    start_date:datetime=Field(default_factory=datetime.utcnow)
    
    
class CustomerPlan(CustomerPlanBase, table=True):
    id:Optional[int]=Field(default=None,primary_key=True)
    customer_id:int=Field(foreign_key="customer.id")
    plan_id:int=Field(foreign_key="plan.id")
    
    
    customer:Optional["Customer"]=Relationship(back_populates="subscriptions")
    plan: Optional["Plan"]=Relationship(back_populates="subscriptions")
    transactions: List["Transaction"]=Relationship(back_populates="subscription")
    
class CustomerPlanCreate(CustomerPlanBase):
    customer_id:int
    plan_id:int

class CustomerPlanRead(CustomerPlanBase):
    id:int 
    
class CustomerPlanUpdate(SQLModel):
    status:SubscriptionStatus|None