from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas, auth as auth_utils

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.get("", response_model=list[schemas.OrderOut])
def list_orders(skip: int = 0, limit: int = 50,
                db: Session = Depends(get_db), _=Depends(auth_utils.get_current_user)):
    return db.query(models.Order).order_by(models.Order.created_at.desc()).offset(skip).limit(limit).all()


@router.post("", response_model=schemas.OrderOut)
def create_order(data: schemas.OrderCreate, db: Session = Depends(get_db),
                 _=Depends(auth_utils.get_current_user)):
    client = db.query(models.Client).filter(models.Client.id == data.client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client introuvable")

    total = 0.0
    order = models.Order(client_id=data.client_id, status=data.status, total=0.0)
    db.add(order)
    db.flush()

    for item_data in data.items:
        product = db.query(models.Product).filter(models.Product.id == item_data.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Produit {item_data.product_id} introuvable")
        if product.quantity < item_data.quantity:
            raise HTTPException(status_code=400, detail=f"Stock insuffisant pour {product.name}")
        product.quantity -= item_data.quantity
        item = models.OrderItem(
            order_id=order.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity,
            unit_price=item_data.unit_price,
        )
        total += item_data.quantity * item_data.unit_price
        db.add(item)

    order.total = total
    db.commit()
    db.refresh(order)
    return order


@router.get("/{order_id}", response_model=schemas.OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db),
              _=Depends(auth_utils.get_current_user)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable")
    return order


@router.patch("/{order_id}/status")
def update_order_status(order_id: int, status: str, db: Session = Depends(get_db),
                        _=Depends(auth_utils.get_current_user)):
    allowed = ["pending", "confirmed", "delivered", "cancelled"]
    if status not in allowed:
        raise HTTPException(status_code=400, detail=f"Statut invalide. Valeurs: {allowed}")
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable")
    order.status = status
    db.commit()
    return {"id": order.id, "status": order.status}
