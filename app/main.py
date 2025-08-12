from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import Depends, FastAPI,requests, security,HTTPException, status
from app.database import create_db_and_tables
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from app.middlewares import LogginMiddleware

from app.routers import health_router
from app.routers import customer_router
from app.routers import plan_router
from app.routers import customerPlan_route
from app.routers import invoice_route
from app.routers import transaction_route

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)
app.add_middleware(LogginMiddleware)
app.include_router(health_router, prefix="/health", tags=["health"])
app.include_router(customer_router, prefix="/customer", tags=["customer"])
app.include_router(plan_router, prefix="/plan", tags=["plan"])
app.include_router(invoice_route, prefix="/invoice", tags=["invoice"])
app.include_router(customerPlan_route, prefix="/customerPlan", tags=["customerPlan"])
app.include_router(transaction_route, prefix="/transaction", tags=["transaction"])

security=HTTPBasic()

@app.get("/")
async def root(credentials:Annotated[HTTPBasicCredentials, Depends(security)]):
    print(credentials)
    if credentials.username=="Brian" and credentials.password == "aira":
        return {"message": f"Hola, {credentials.username}"}
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

