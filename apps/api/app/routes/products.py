from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth import get_current_employee
from app.dependencies.db import get_db
from packages.database.repositories.product_repository import ProductRepository
from packages.schemas.product import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(
    prefix="/products", tags=["products"], dependencies=[Depends(get_current_employee)]
)


@router.get("", response_model=list[ProductRead])
async def list_products(db: AsyncSession = Depends(get_db)):
    return await ProductRepository(db).list()


@router.post("", response_model=ProductRead, status_code=201)
async def create_product(payload: ProductCreate, db: AsyncSession = Depends(get_db)):
    product = await ProductRepository(db).create(**payload.model_dump())
    await db.commit()
    return product


@router.get("/{product_id}", response_model=ProductRead)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    product = await ProductRepository(db).get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.patch("/{product_id}", response_model=ProductRead)
async def update_product(
    product_id: int, payload: ProductUpdate, db: AsyncSession = Depends(get_db)
):
    repo = ProductRepository(db)
    product = await repo.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    product = await repo.update(product, **payload.model_dump(exclude_unset=True))
    await db.commit()
    return product


@router.delete("/{product_id}", status_code=204)
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    repo = ProductRepository(db)
    product = await repo.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    await repo.delete(product)
    await db.commit()
