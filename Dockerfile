# syntax=docker/dockerfile:1

FROM python:3.12-slim AS builder
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install dependencies inside a venv so we can copy just the environment layer into runtime
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt ./
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"
WORKDIR /app

# Copy preinstalled venv from builder stage
COPY --from=builder /opt/venv /opt/venv

# Copy application source
COPY . .

EXPOSE 8000

# Use the FastAPI app defined in aios_service.api
CMD ["uvicorn", "aios_service.api:app", "--host", "0.0.0.0", "--port", "8000"]
