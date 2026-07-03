FROM python:3.11-slim

WORKDIR /repo

# Install just apps/api first so dependency layers cache independently
# of changes to packages/ (models, schemas, etc.)
COPY apps/api apps/api
RUN pip install --no-cache-dir ./apps/api

COPY packages packages

ENV PYTHONPATH=/repo
WORKDIR /repo/apps/api

EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
