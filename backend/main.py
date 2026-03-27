from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine
import models
from routers import auth, products, clients, orders, dashboard
from sqlalchemy.orm import Session
from database import SessionLocal
import auth as auth_utils

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Stock & Clients Manager",
    description="API de gestion des stocks et clients",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(clients.router)
app.include_router(orders.router)
app.include_router(dashboard.router)


@app.on_event("startup")
def seed_admin():
    db: Session = SessionLocal()
    try:
        existing = db.query(models.User).filter(models.User.username == "admin").first()
        if not existing:
            admin = models.User(
                username="admin",
                email="admin@hub.local",
                hashed_password=auth_utils.get_password_hash("admin123"),
                role="admin",
            )
            db.add(admin)
            # Seed demo categories
            cat1 = models.Category(name="Électronique", description="Appareils électroniques")
            cat2 = models.Category(name="Bureautique", description="Matériel de bureau")
            db.add_all([cat1, cat2])
            db.flush()
            # Seed demo products
            demo_products = [
                models.Product(name="Laptop Pro 15", reference="LAP-001", price=1299.99, quantity=12, alert_threshold=3, category_id=cat1.id),
                models.Product(name="Souris sans fil", reference="MOU-002", price=29.99, quantity=4, alert_threshold=5, category_id=cat1.id),
                models.Product(name="Clavier mécanique", reference="KEY-003", price=89.99, quantity=8, alert_threshold=3, category_id=cat1.id),
                models.Product(name="Écran 27\"", reference="MON-004", price=349.99, quantity=2, alert_threshold=3, category_id=cat1.id),
                models.Product(name="Ramette A4 500f", reference="PAP-005", price=8.50, quantity=50, alert_threshold=10, category_id=cat2.id),
                models.Product(name="Stylo bille (x10)", reference="STY-006", price=4.99, quantity=3, alert_threshold=5, category_id=cat2.id),
            ]
            db.add_all(demo_products)
            # Seed demo clients
            demo_clients = [
                models.Client(name="Marie Dupont", email="marie@example.com", phone="0612345678", company="TechCorp SA"),
                models.Client(name="Jean Martin", email="jean@example.com", phone="0698765432", company="Bureau Plus"),
                models.Client(name="Sophie Bernard", email="sophie@example.com", phone="0677889900", company="Innovate SARL"),
            ]
            db.add_all(demo_clients)
            db.commit()
    finally:
        db.close()


@app.get("/")
def root():
    return {"message": "Stock & Clients Manager API", "docs": "/docs"}
