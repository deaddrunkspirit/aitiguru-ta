from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict

from app.db import crud
from app.db.models import Base
from app.db.session import SessionLocal
from app.services.utils import create_mock_data
from app.services.orders import OrdersService

router = APIRouter()
orders_service = OrdersService()

def get_session():
    with SessionLocal() as session:
        yield session

@router.get("/")
def ping():
    return {"status": "ok"}


@router.get("/clients/totals", response_model=List[Dict])
def get_client_totals(session: Session = Depends(get_session)):
    try:
        result = crud.get_client_totals(session)
        return [{"client": r[0], "total_spent": float(r[1])} for r in result]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/categories/children", response_model=List[Dict])
def get_category_children(session: Session = Depends(get_session)):
    try:
        result = crud.get_category_children(session)
        return [{"category": r[0], "children_count": r[1]} for r in result]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/products/top5_last_month", response_model=List[Dict])
def get_top5_products_last_month(session: Session = Depends(get_session)):
    try:
        result = crud.get_top5_products(session)
        return [
            {"product": r[0], "root_category": r[1], "items_sold": r[2]}
            for r in result
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/clients/totals_raw", response_model=List[Dict])
def get_client_totals_raw(session: Session = Depends(get_session)):
    try:
        result = crud.get_client_totals_raw(session)
        return [{"client": r[0], "total_spent": float(r[1])} for r in result]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/categories/children_raw", response_model=List[Dict])
def get_category_children_raw(session: Session = Depends(get_session)):
    try:
        result = crud.get_category_children_raw(session)
        return [{"category": r[0], "children_count": r[1]} for r in result]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/products/top5_last_month_raw", response_model=List[Dict])
def get_top5_products_last_month_raw(session: Session = Depends(get_session)):
    try:
        result = crud.get_top5_products_raw(session)
        return [
            {"product": r[0], "root_category": r[1], "items_sold": r[2]}
            for r in result
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



@router.post("/orders/{order_id}/add_product")
def add_product_to_order(
        order_id: int,
        product_id: int = Query(..., description="ID of the product to add"),
        quantity: int = Query(..., gt=0, description="Quantity to add"),
        session: Session = Depends(get_session)
):
    try:
        return orders_service.add_product_to_order(session, order_id, product_id, quantity)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/seed_data")
def seed_data():
    try:
        create_mock_data()
        return {"message": "Mock data created successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

