from fastapi import FastAPI
from .database import Base, engine
from .routers import auth, sweets

app = FastAPI(title="Sweet Shop Management System")

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

app.include_router(auth.router, prefix="/api/auth")
app.include_router(sweets.router, prefix="/api/sweets")

@app.get("/")
def root():
    return {"message": "Sweet Shop API running"}
