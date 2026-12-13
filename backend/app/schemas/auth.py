from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, StringConstraints


def password_size(password: str) -> str:
    if len(password.encode()) > 72:
        raise ValueError("Password must be at most 72 UTF-8 bytes")
    return password


Password = Annotated[str, StringConstraints(min_length=1), AfterValidator(password_size)]


class Credentials(BaseModel):
    email: EmailStr
    password: Password


class Registration(Credentials):
    model_config = ConfigDict(extra="forbid")

    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    password: Annotated[Password, StringConstraints(min_length=8)]


class UserView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: str
    role: Literal["user", "admin"]


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
