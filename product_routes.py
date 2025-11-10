from http.client import responses
from itertools import product

from fastapi import APIRouter, Depends, status
from fastapi_jwt_auth2 import AuthJWT
from models import Order , User , Product
from schemas import OrderModel , OrderStatusModel , ProductModel
from database import session , engine
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import HTTPException

product_router = APIRouter(
    prefix="/product",
)

session = session(bind=engine)

@product_router.post("/create", status_code=status.HTTP_201_CREATED)
async def create_product(product: ProductModel , Authorize : AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = Authorize.get_jwt_subject()
    current_user = session.query(User).filter(User.username == user).first()
    if current_user.is_staff:
        new_product = Product(
            name=product.name,
            price=product.price,
        )

        session.add(new_product)
        session.commit()

        data={
            "success": True,
            "code": 201,
            "message": "Product created successfully",
            "data":{
                "id": new_product.id,
                "name": new_product.name,
                "price": new_product.price,
            }
        }
        return jsonable_encoder(data)
    else:
        raise HTTPException(status_code=403, detail="Unauthorized Access")


@product_router.get("/list" , status_code=status.HTTP_200_OK)
async def list_products(Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = Authorize.get_jwt_subject()
    current_user = session.query(User).filter(User.username == user).first()

    if current_user.is_staff:
        products = session.query(Product).all()
        custom_date = [
            {
                "id": product.id,
                "name":product.name,
                "price":product.price,

            }
            for product in products
        ]
        return jsonable_encoder(custom_date)
    else:
        raise HTTPException(status_code=403, detail="Only supper admin can see all products")

@product_router.get("/{id}" , status_code=status.HTTP_200_OK)
async def get_pdouct_by_id(id: int , Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = Authorize.get_jwt_subject()
    current_user = session.query(User).filter(User.username == user).first()

    if current_user.is_staff:
        product = session.query(Product).filter(Product.id == id).first()
        if product:
            custom_product = {
                "id": product.id,
                "name": product.name,
                "price": product.price,
            }
        else:
            raise HTTPException(status_code=404, detail="Product not found")

        return jsonable_encoder(custom_product)
    else:
        raise HTTPException(status_code=403, detail="Only supper admin can see this products")

@product_router.delete("/{id}" , status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(id: int , Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = Authorize.get_jwt_subject()
    current_user = session.query(User).filter(User.username == user).first()

    if current_user.is_staff:
        product = session.query(Product).filter(Product.id == id).first()
        if product:
            session.delete(product)
            session.commit()
            data={
                "success": True,
                "code": 204,
                "message": "Product deleted successfully ",
            }
            return  jsonable_encoder(data)
        else :
            raise HTTPException(status_code=404, detail="Bu Product topilmadi")
    else:
        raise HTTPException(status_code=403, detail="Only supper admin can see this products")


@product_router.put("/{id}/update" , status_code=status.HTTP_200_OK)
async def update_product(id: int , update_date : ProductModel ,  Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = Authorize.get_jwt_subject()
    current_user = session.query(User).filter(User.username == user).first()
    if current_user.is_staff:
        product = session.query(Product).filter(Product.id == id).first()

        if product:
            for key , value in update_date.dict(exclude_unset=True).items():
                setattr(product, key, value)
            session.commit()
            data = {
                "success": True,
                "code": 204,
                "message": "Product updated successfully ",
                "data":{
                    "id": product.id,
                    "name": product.name,
                    "price": product.price,
                }
            }

            return jsonable_encoder(data)
        else:
            raise HTTPException(status_code=403, detail="Only supper admin update")
    else:
        raise HTTPException(status_code=403, detail="Only supper admin allowed update products")
            # product.name = update_date.name
            # product.price = update_date.price


