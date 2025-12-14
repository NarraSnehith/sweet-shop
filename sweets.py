from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ..models import Sweet
from ..schemas import SweetCreate, SweetUpdate, SweetResponse
from ..database import get_db
from ..dependencies import get_current_user, require_admin

router = APIRouter(
    prefix="/sweets",   # ✅ FIXED
    tags=["Sweets"]
)

# ------------------ CREATE SWEET (ADMIN) ------------------
@router.post(
    "",
    response_model=SweetResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)]
)
def create_sweet(sweet: SweetCreate, db: Session = Depends(get_db)):
    new_sweet = Sweet(**sweet.dict())
    db.add(new_sweet)
    db.commit()
    db.refresh(new_sweet)
    return new_sweet

# ------------------ GET ALL SWEETS ------------------
@router.get("", response_model=List[SweetResponse])
def get_all_sweets(db: Session = Depends(get_db)):
    return db.query(Sweet).all()

# ------------------ SEARCH SWEETS ------------------
@router.get("/search", response_model=List[SweetResponse])
def search_sweets(
    name: Optional[str] = None,
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Sweet)

    if name:
        query = query.filter(Sweet.name.ilike(f"%{name}%"))
    if category:
        query = query.filter(Sweet.category.ilike(f"%{category}%"))
    if min_price is not None:
        query = query.filter(Sweet.price >= min_price)
    if max_price is not None:
        query = query.filter(Sweet.price <= max_price)

    return query.all()

# ------------------ UPDATE SWEET (ADMIN) ------------------
@router.put(
    "/{sweet_id}",
    response_model=SweetResponse,
    dependencies=[Depends(require_admin)]
)
def update_sweet(
    sweet_id: int,
    sweet: SweetUpdate,
    db: Session = Depends(get_db)
):
    db_sweet = db.query(Sweet).filter(Sweet.id == sweet_id).first()
    if not db_sweet:
        raise HTTPException(status_code=404, detail="Sweet not found")

    for key, value in sweet.dict(exclude_unset=True).items():
        setattr(db_sweet, key, value)

    db.commit()
    db.refresh(db_sweet)
    return db_sweet

# ------------------ DELETE SWEET (ADMIN) ------------------
@router.delete(
    "/{sweet_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)]
)
def delete_sweet(sweet_id: int, db: Session = Depends(get_db)):
    sweet = db.query(Sweet).filter(Sweet.id == sweet_id).first()
    if not sweet:
        raise HTTPException(status_code=404, detail="Sweet not found")

    db.delete(sweet)
    db.commit()

# ------------------ PURCHASE SWEET ------------------
@router.post("/{sweet_id}/purchase")
def purchase_sweet(
    sweet_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    sweet = db.query(Sweet).filter(Sweet.id == sweet_id).first()
    if not sweet:
        raise HTTPException(status_code=404, detail="Sweet not found")

    if sweet.quantity <= 0:
        raise HTTPException(status_code=400, detail="Sweet out of stock")

    sweet.quantity -= 1
    db.commit()

    return {"message": "Sweet purchased successfully"}

# ------------------ RESTOCK SWEET (ADMIN) ------------------
@router.post(
    "/{sweet_id}/restock",
    dependencies=[Depends(require_admin)]
)
def restock_sweet(
    sweet_id: int,
    quantity: int = 10,
    db: Session = Depends(get_db)
):
    sweet = db.query(Sweet).filter(Sweet.id == sweet_id).first()
    if not sweet:
        raise HTTPException(status_code=404, detail="Sweet not found")

    sweet.quantity += quantity
    db.commit()

    return {"message": "Sweet restocked successfully"}
