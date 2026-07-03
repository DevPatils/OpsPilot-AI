import asyncio

from sqlalchemy import text

from packages.database.connection import async_session_factory
from packages.database.models import (
    Customer,
    Employee,
    Invoice,
    Meeting,
    Order,
    Product,
    SupportTicket,
    Task,
)
from packages.shared.security import hash_password
from scripts.generate_fake_data import (
    generate_customers,
    generate_employees,
    generate_invoices,
    generate_meetings,
    generate_orders,
    generate_products,
    generate_support_tickets,
    generate_tasks,
)

CUSTOMER_COUNT = 30
PRODUCT_COUNT = 20
EMPLOYEE_COUNT = 10
ORDER_COUNT = 80
MEETING_COUNT = 15
TICKET_COUNT = 20
INVOICE_COUNT = 30
TASK_COUNT = 25


async def seed() -> None:
    async with async_session_factory() as session:
        await session.execute(
            text(
                "TRUNCATE customers, products, employees, orders, meetings, "
                "support_tickets, invoices, tasks RESTART IDENTITY CASCADE"
            )
        )

        customers = [Customer(**fields) for fields in generate_customers(CUSTOMER_COUNT)]
        products = [Product(**fields) for fields in generate_products(PRODUCT_COUNT)]
        employees = []
        for fields in generate_employees(EMPLOYEE_COUNT):
            password = fields.pop("password")
            employees.append(Employee(**fields, hashed_password=hash_password(password)))

        session.add_all(customers + products + employees)
        await session.flush()

        customer_ids = [c.id for c in customers]
        product_ids = [p.id for p in products]
        employee_ids = [e.id for e in employees]

        orders = [
            Order(**fields)
            for fields in generate_orders(ORDER_COUNT, customer_ids, product_ids)
        ]
        meetings = [
            Meeting(**fields)
            for fields in generate_meetings(MEETING_COUNT, employee_ids, customer_ids)
        ]
        tickets = [
            SupportTicket(**fields)
            for fields in generate_support_tickets(TICKET_COUNT, customer_ids)
        ]
        invoices = [
            Invoice(**fields) for fields in generate_invoices(INVOICE_COUNT, customer_ids)
        ]
        tasks = [Task(**fields) for fields in generate_tasks(TASK_COUNT, employee_ids)]

        session.add_all(orders + meetings + tickets + invoices + tasks)
        await session.commit()

    print(
        f"Seeded {CUSTOMER_COUNT} customers, {PRODUCT_COUNT} products, "
        f"{EMPLOYEE_COUNT} employees, {ORDER_COUNT} orders, {MEETING_COUNT} meetings, "
        f"{TICKET_COUNT} support tickets, {INVOICE_COUNT} invoices, {TASK_COUNT} tasks."
    )
    print("Login with: admin@opspilot.ai / admin123")


if __name__ == "__main__":
    asyncio.run(seed())
