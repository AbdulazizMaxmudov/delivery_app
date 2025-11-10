from http.client import responses
from itertools import product

from fastapi import APIRouter, Depends, status
from fastapi_jwt_auth2 import AuthJWT
from models import Order , User , Product
from schemas import OrderModel , OrderStatusModel
from database import session , engine
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import HTTPException

order_router = APIRouter(
    prefix="/order",
)

session = session(bind=engine)
@order_router.get("/")
async def welcome(Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    return {"message": "BU ORDER ROUTE Sahifasi"}


@order_router.post("/make" , status_code=status.HTTP_201_CREATED)
async def make_order(order: OrderModel , Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    current_user = Authorize.get_jwt_subject()
    user = session.query(User).filter(User.username == current_user).first()

    new_order = Order (
        quantity = order.quantity,
        product_id= order.product_id
    )
    new_order.user = user
    session.add(new_order)
    session.commit()

    data = {
        "success": True,
        "code":201,
        "message": "Order created successfully",
        "data":  {
            "id": new_order.id,
            "pdouct":{
                "id":new_order.product.id,
                "name":new_order.product.name,
                "price":new_order.product.price,
            },
            "quantity": new_order.quantity,
            "order_status": new_order.order_status.value,
            "total_price": new_order.quantity * new_order.product.price,
    }

    }
    return jsonable_encoder(data)

@order_router.get("/list" , status_code=status.HTTP_200_OK)
async def list_orders(Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    current_user = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == current_user).first()

    if user.is_staff:
        orders = session.query(Order).all()
        customer_orders = [
            {
                "id" : order.id,
                "user_id":{
                    "id":order.user.id,
                    "username":order.user.username,
                    "email":order.user.email,
                },
                "product":{
                    "id":order.product.id,
                    "name":order.product.name,
                    "price":order.product.price,
                },
                "quantity":order.quantity,
                "order_stasuses":order.order_status.value,
                "total+_price": order.quantity * order.product.price,
            }
            for order in orders
        ]
        return jsonable_encoder(customer_orders)
    else:
        raise  HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Supper admin ko'ra oladi")


@order_router.get("/{id}" , status_code=status.HTTP_200_OK)
async def get_order(id: int, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = Authorize.get_jwt_subject()
    current_user = session.query(User).filter(User.username == user).first()

    if current_user.is_staff:
        order = session.query(Order).filter(Order.id == id).first()
        if order:
            customer_order = {
                "id":order.id,
                "user_id": {
                    "id": order.user.id,
                    "username": order.user.username,
                    "email": order.user.email,
                },
                 "product":{
                    "id":order.product.id,
                    "name":order.product.name,
                    "price":order.product.price,
                },
                "quantity": order.quantity,
                "order_stasuses": order.order_status.value,
                "total+_price": order.quantity * order.product.price,

            }
            return jsonable_encoder(customer_order)
        else:
            raise HTTPException(status_code=404, detail="Order not found")
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Supper admin ko'ra oladi")


@order_router.get("/user/orders" , status_code=status.HTTP_200_OK)
async def get_user_orders(Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

    username = Authorize.get_jwt_subject()
    user = session.query(User).filter(User.username == username).first()

    orders = user.orders

    customer_orders = [
        {
            "id": order.id,
            "user_id": {
                "id": order.user.id,
                "username": order.user.username,
                "email": order.user.email,
            },
            "product": {
                "id": order.product.id,
                "name": order.product.name,
                "price": order.product.price,
            },
            "quantity": order.quantity,
            "order_stasuses": order.order_status.value,
            "total+_price": order.quantity * order.product.price,
        }
        for order in user.orders
    ]

    return jsonable_encoder(customer_orders)


@order_router.get("/user/order/{id}" , status_code=status.HTTP_200_OK)
async def get_user_order(id: int, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

    username = Authorize.get_jwt_subject()
    user = session.query(User).filter(User.username == username).first()
    order = session.query(Order).filter(Order.id == id , Order.user == user).first()
    if order:
        # Product va User borligini tekshirish
        if not order.product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found for this order")

        order_data = {
            "id": order.id,
            "user_id": {
                "id": order.user.id,
                "username": order.user.username,
                "email": order.user.email,
            },
            "product": {
                "id": order.product.id,
                "name": order.product.name,
                "price": order.product.price,
            },
            "quantity": order.quantity,
            "order_statuses": order.order_status.value,
            "total_price": order.quantity * order.product.price,
        }
        return jsonable_encoder(order_data)
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")


@order_router.put("/{id}/update", status_code=status.HTTP_200_OK)
async def update_order(id: int, order: OrderModel, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    username = Authorize.get_jwt_subject()

    # Order topish
    order_to_update = session.query(Order).filter(Order.id == id).first()

    if not order_to_update:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    # User tekshirish - TO'G'RILANDI!
    if order_to_update.user.username != username:  # ← != (NOT EQUAL)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot update other users' orders"
        )

    # Update qilish
    order_to_update.quantity = order.quantity

    if order.product_id:  # Agar product_id berilgan bo'lsa
        # Product mavjudligini tekshirish
        product = session.query(Product).filter(Product.id == order.product_id).first()
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        order_to_update.product_id = order.product_id

    session.commit()
    session.refresh(order_to_update)

    # Response
    custom_data = {
        "success": True,
        "code": 200,
        "message": "Order updated successfully",
        "data": {
            "id": order_to_update.id,  # ← order_to_update
            "quantity": order_to_update.quantity,
            "product_id": order_to_update.product_id,
            "order_status": order_to_update.order_status.value,
            "user": {
                "id": order_to_update.user.id,
                "username": order_to_update.user.username
            }
        }
    }

    return jsonable_encoder(custom_data)  # ← return, raise emas!


@order_router.patch("/{id}/update-status", status_code=status.HTTP_200_OK)
async def update_order_status(id: int, order:OrderStatusModel ,  Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    username = Authorize.get_jwt_subject()
    user = session.query(User).filter(User.username == username).first()

    if user.is_staff:
        order_to_update = session.query(Order).filter(Order.id == id).first()
        order_to_update.order_status = order.order_status
        session.commit()

        custom_response = {
            "success": True,
            "code": 200,
            "message": "Order status updated successfully",
            "data": {
                "id": order_to_update.id,
                "quantity": order_to_update.quantity,
                "status":order_to_update.order_status
            }
        }

        return jsonable_encoder(custom_response)


@order_router.delete("/{id}/delete", status_code=status.HTTP_200_OK)
async def delete_order(id: int, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    username = Authorize.get_jwt_subject()
    user = session.query(User).filter(User.username == username).first()

    order = session.query(Order).filter(Order.id == id).first()
    if order.user !=user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You cannot delete this order" )
    if order.order_status != "PENDING":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You cannot delete  status  order")

    session.delete(order)
    session.commit()
    custom_res = {
        "success": True,
        "code": 200,
        "message": "Order deleted successfully",
        "data":None
    }

    return jsonable_encoder(custom_res)