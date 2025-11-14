from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlmodel import create_engine, SQLModel, Session, select
from starlette import status

from models import User, Item, ItemBase, UpdateItem, PublicUser, UserCreate, generate_salt, hash_password
from typing import Annotated

import secrets

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)

app = FastAPI()

security = HTTPBasic()

CredentialsDep = Annotated[HTTPBasicCredentials, Depends(security)]

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/items")
async def get_items(session: SessionDep) -> list[Item]:
    return session.exec(select(Item)).all()


@app.get("/items/{item_id}")
async def get_item(item_id: int, session: Session = Depends(get_session)):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@app.post("/items")
async def create_item(item: ItemBase, session: Session = Depends(get_session)):
    db_item = Item.model_validate(item)
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@app.put("/items/{item_id}")
async def update_item(item_id: int, item: UpdateItem, session: Session = Depends(get_session)):
    item_db = session.get(Item, item_id)
    if not item_db:
        raise HTTPException(status_code=404, detail="Item not found")
    item_data = item.model_dump(exclude_unset=True)
    item_db.sqlmodel_update(item_data)
    session.add(item_db)
    session.commit()
    session.refresh(item_db)
    return item_db


@app.delete("/items/{item_id}")
async def delete_item(item_id: int, session: Session = Depends(get_session)):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    session.delete(item)
    session.commit()
    return {"ok": True}


@app.get("/users", response_model=list[PublicUser])
async def get_users(session: Session = Depends(get_session)):
    return session.exec(select(User)).all()


@app.post("/users", response_model=PublicUser)
async def create_user(user: UserCreate, session: Session = Depends(get_session)):
    salt = generate_salt()
    hashed_password = hash_password(user.password, salt)
    db_user = User(
        username=user.username,
        hashed_password=hashed_password,
        salt=salt
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def authenticate_user(
        credentials: CredentialsDep,
        session: Session = Depends(get_session)
):
    username = credentials.username
    password = credentials.password

    statement = select(User).where(User.username == username)
    user = session.exec(statement).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Basic"}
        )

    hashed_input_password = hash_password(password, user.salt)

    if hashed_input_password != user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Basic"}
        )
    return user

@app.get("/users/me", response_model=PublicUser)
async def get_me(user: User = Depends(authenticate_user), session: Session = Depends(get_session)):
    return session.exec(select(User).where(User.username == user.username)).first()

@app.delete("/users/{user_id}", response_model=PublicUser)
async def delete_user(user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Item not found")
    session.delete(user)
    session.commit()
    return {"ok": True}
