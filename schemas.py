from pydantic import BaseModel
from typing import Optional



class SingUpModel(BaseModel):
    id: Optional[int] = None
    username: str
    email: str
    password: str
    is_staff: Optional[bool] = False
    is_active: Optional[bool] = True


    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "username":"asiancoder",
                "email":"alazizmaxmudov@gmail.com",
                "password":"razdvatri",
                "is_staff":False,
                "is_active":True,
            }
        }