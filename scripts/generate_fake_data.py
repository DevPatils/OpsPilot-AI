import random
from datetime import timezone

from faker import Faker

fake = Faker()

CUSTOMER_TIERS = ["standard", "premium", "enterprise"]
PRODUCT_CATEGORIES = ["Electronics", "Software", "Hardware", "Services", "Accessories"]
EMPLOYEE_DEPARTMENTS = ["Sales", "Support", "Engineering", "Finance", "HR", "Operations"]
EMPLOYEE_ROLES = ["Manager", "Associate", "Director", "Specialist", "Lead"]
ORDER_STATUSES = ["pending", "completed", "cancelled", "shipped"]
TICKET_PRIORITIES = ["low", "normal", "high", "urgent"]
TICKET_STATUSES = ["open", "in_progress", "resolved", "closed"]
TASK_STATUSES = ["pending", "in_progress", "completed"]


def generate_customers(count: int) -> list[dict]:
    return [
        {
            "name": fake.name(),
            "email": fake.unique.email(),
            "phone": fake.phone_number(),
            "tier": random.choice(CUSTOMER_TIERS),
            "city": fake.city(),
        }
        for _ in range(count)
    ]


def generate_products(count: int) -> list[dict]:
    return [
        {
            "name": fake.catch_phrase(),
            "category": random.choice(PRODUCT_CATEGORIES),
            "price": fake.pydecimal(left_digits=3, right_digits=2, positive=True),
            "stock": random.randint(0, 500),
        }
        for _ in range(count)
    ]


def generate_employees(count: int) -> list[dict]:
    employees = [
        {
            "name": "Admin User",
            "department": "Operations",
            "role": "Administrator",
            "email": "admin@opspilot.ai",
            "password": "admin123",
        }
    ]
    for _ in range(count - 1):
        employees.append(
            {
                "name": fake.name(),
                "department": random.choice(EMPLOYEE_DEPARTMENTS),
                "role": random.choice(EMPLOYEE_ROLES),
                "email": fake.unique.email(),
                "password": "password123",
            }
        )
    return employees


def generate_orders(count: int, customer_ids: list[int], product_ids: list[int]) -> list[dict]:
    return [
        {
            "customer_id": random.choice(customer_ids),
            "product_id": random.choice(product_ids),
            "amount": fake.pydecimal(left_digits=3, right_digits=2, positive=True),
            "order_date": fake.date_time_between(
                start_date="-1y", end_date="now", tzinfo=timezone.utc
            ),
            "status": random.choice(ORDER_STATUSES),
        }
        for _ in range(count)
    ]


def generate_meetings(
    count: int, employee_ids: list[int], customer_ids: list[int]
) -> list[dict]:
    return [
        {
            "employee_id": random.choice(employee_ids),
            "customer_id": random.choice(customer_ids),
            "date": fake.date_time_between(
                start_date="-30d", end_date="+30d", tzinfo=timezone.utc
            ),
        }
        for _ in range(count)
    ]


def generate_support_tickets(count: int, customer_ids: list[int]) -> list[dict]:
    return [
        {
            "customer_id": random.choice(customer_ids),
            "priority": random.choice(TICKET_PRIORITIES),
            "status": random.choice(TICKET_STATUSES),
        }
        for _ in range(count)
    ]


def generate_invoices(count: int, customer_ids: list[int]) -> list[dict]:
    return [
        {
            "customer_id": random.choice(customer_ids),
            "amount": fake.pydecimal(left_digits=3, right_digits=2, positive=True),
            "paid": random.choice([True, False]),
        }
        for _ in range(count)
    ]


def generate_tasks(count: int, employee_ids: list[int]) -> list[dict]:
    return [
        {
            "employee_id": random.choice(employee_ids),
            "status": random.choice(TASK_STATUSES),
            "deadline": fake.date_between(start_date="today", end_date="+60d"),
        }
        for _ in range(count)
    ]
