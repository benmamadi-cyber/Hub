from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
import models, auth as auth_utils

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
def get_stats(db: Session = Depends(get_db), _=Depends(auth_utils.get_current_user)):
    total_products = db.query(models.Product).count()
    total_clients = db.query(models.Client).count()
    total_orders = db.query(models.Order).count()
    low_stock_count = db.query(models.Product).filter(
        models.Product.quantity <= models.Product.alert_threshold
    ).count()

    revenue = db.query(func.sum(models.Order.total)).filter(
        models.Order.status.in_(["confirmed", "delivered"])
    ).scalar() or 0.0

    pending_orders = db.query(models.Order).filter(models.Order.status == "pending").count()

    return {
        "total_products": total_products,
        "total_clients": total_clients,
        "total_orders": total_orders,
        "low_stock_count": low_stock_count,
        "revenue": round(revenue, 2),
        "pending_orders": pending_orders,
    }


@router.get("/low-stock")
def get_low_stock(db: Session = Depends(get_db), _=Depends(auth_utils.get_current_user)):
    products = db.query(models.Product).filter(
        models.Product.quantity <= models.Product.alert_threshold
    ).all()
    return [{"id": p.id, "name": p.name, "reference": p.reference,
             "quantity": p.quantity, "alert_threshold": p.alert_threshold} for p in products]


@router.get("/recent-orders")
def get_recent_orders(db: Session = Depends(get_db), _=Depends(auth_utils.get_current_user)):
    orders = db.query(models.Order).order_by(models.Order.created_at.desc()).limit(10).all()
    return [
        {
            "id": o.id,
            "client": o.client.name if o.client else "—",
            "total": o.total,
            "status": o.status,
            "created_at": o.created_at.isoformat(),
        }
        for o in orders
    ]


@router.get("/orders-by-status")
def get_orders_by_status(db: Session = Depends(get_db), _=Depends(auth_utils.get_current_user)):
    result = db.query(models.Order.status, func.count(models.Order.id)).group_by(models.Order.status).all()
    return [{"status": r[0], "count": r[1]} for r in result]
