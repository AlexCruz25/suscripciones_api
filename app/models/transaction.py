from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
 
class TransactionBase(SQLModel):
    amount:float
    transaction_date:datetime=Field(default_factory=datetime.utcnow)
    method: str # ¡Nuevo campo para el método de pago!
    
class Transaction(TransactionBase, table=True):
    id: Optional[int]=Field(default=None, primary_key=True)
    subscription_id: int = Field(foreign_key="customerplan.id")
    
    subscription:Optional["CustomerPlan"]=Relationship(back_populates="transactions")
    invoice: Optional["Invoice"]=Relationship(back_populates="transaction")
    
class TransactionCreate(TransactionBase):
    subscription_id:int
#    pass

class TransactionRead(TransactionBase):
    id:int
    subscription_id:int
    
class TransactionUpdate(SQLModel):
    amount:float|None
    subscription:int|None
    method: str | None # ¡Nuevo campo!