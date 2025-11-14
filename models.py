from sqlmodel import SQLModel, Field
import hashlib
import os


def generate_salt() -> str:
    return os.urandom(16).hex()


def hash_password(password: str, salt: str) -> str:
    return hashlib.sha512((password + salt).encode()).hexdigest()


class UserBase(SQLModel):
    username: str = Field(index=True, unique=True)


class User(UserBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    hashed_password: str = Field(index=True)
    salt: str  = Field(index=True)


class PublicUser(UserBase):
    id: int


class UserCreate(UserBase):
    password: str


class ItemBase(SQLModel):
    name: str = Field(default=None, index=True)
    price: float = Field(default=None, index=True)


class Item(ItemBase, table=True):
    id: int | None = Field(default=None, primary_key=True)


class UpdateItem(ItemBase):
    name: str | None = None
    price: float | None = None

