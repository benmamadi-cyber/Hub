from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from database import get_db
import models, schemas, auth as auth_utils

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("/categories", response_model=list[schemas.CategoryOut])
def list_categories(db: Session = Depends(get_db),
                    _=Depends(auth_utils.get_current_user)):
    return db.query(models.Category).all()


@router.post("/categories", response_model=schemas.CategoryOut)
def create_category(data: schemas.CategoryCreate, db: Session = Depends(get_db),
                    _=Depends(auth_utils.require_admin)):
    cat = models.Category(**data.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.get("", response_model=list[schemas.ProductOut])
def list_products(
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    low_stock: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _=Depends(auth_utils.get_current_user),
):
    q = db.query(models.Product)
    if search:
        q = q.filter(
            models.Product.name.ilike(f"%{search}%") |
            models.Product.reference.ilike(f"%{search}%")
        )
    if category_id:
        q = q.filter(models.Product.category_id == category_id)
    if low_stock:
        q = q.filter(models.Product.quantity <= models.Product.alert_threshold)
    return q.offset(skip).limit(limit).all()


@router.post("", response_model=schemas.ProductOut)
def create_product(data: schemas.ProductCreate, db: Session = Depends(get_db),
                   _=Depends(auth_utils.get_current_user)):
    if db.query(models.Product).filter(models.Product.reference == data.reference).first():
        raise HTTPException(status_code=400, detail="Référence déjà utilisée")
    product = models.Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db),
                _=Depends(auth_utils.get_current_user)):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    return product


@router.put("/{product_id}", response_model=schemas.ProductOut)
def update_product(product_id: int, data: schemas.ProductUpdate,
                   db: Session = Depends(get_db), _=Depends(auth_utils.get_current_user)):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db),
                   _=Depends(auth_utils.require_admin)):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    db.delete(product)
    db.commit()
    return {"message": "Produit supprimé"}


@router.patch("/{product_id}/stock")
def update_stock(product_id: int, quantity: int, db: Session = Depends(get_db),
                 _=Depends(auth_utils.get_current_user)):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    product.quantity = quantity
    db.commit()
    db.refresh(product)
    return {"id": product.id, "name": product.name, "quantity": product.quantity}
