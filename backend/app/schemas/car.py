from pydantic import BaseModel


class CarBase(BaseModel):
    make: str
    model: str
    year: int
    price: float
    color: str | None = None
    url: str


class CarOut(CarBase):
    id: int

    class Config:
        orm_mode = True

