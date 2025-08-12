from sqlmodel import SQLModel, create_engine, Session
from typing import Annotated
from fastapi import Depends

print(SQLModel.metadata.tables.keys())
DATABASE_URL = "mysql+pymysql://usuario:123456@localhost:3308/suscripciones"
engine = create_engine(DATABASE_URL, echo=True)
 
def get_session():
    session = Session(engine)
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

SessionDep = Annotated[Session, Depends(get_session)]

def create_db_and_tables():
    
    SQLModel.metadata.create_all(engine)
#     from sqlmodel import SQLModel

# print("Tablas registradas:")
# for table in SQLModel.metadata.tables:
#     print("-", table)
