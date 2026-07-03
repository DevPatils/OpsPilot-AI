from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.routes import (
    auth,
    customers,
    employees,
    invoices,
    meetings,
    orders,
    products,
    support_tickets,
    tasks,
)
from packages.database.connection import engine

app = FastAPI(title="OpsPilot AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(customers.router)
app.include_router(products.router)
app.include_router(employees.router)
app.include_router(orders.router)
app.include_router(meetings.router)
app.include_router(support_tickets.router)
app.include_router(invoices.router)
app.include_router(tasks.router)


@app.get("/health")
async def health():
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    return {"status": "ok"}
