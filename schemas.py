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


class Settings(BaseModel):
    authjwt_secret_key: str = 'bc4bd6309424413919a6bf1ca91b487cdf1c281f1f44ed711afff42156996977'



class LoginModel(BaseModel):
    username_or_email: str
    password: str

    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "username_or_email":"asiancoder",
                "password":"",
            }
        }