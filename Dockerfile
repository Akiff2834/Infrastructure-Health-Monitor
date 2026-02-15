# ── Stage 1: Base Image ────────────────────────────────────────
# We use a slim Python image to keep the container small (~50MB vs ~900MB full)
FROM python:3.11-slim

# ── Stage 2: Set Working Directory ────────────────────────────
WORKDIR /app

# ── Stage 3: Install Dependencies ─────────────────────────────
# Copy requirements first — Docker caches this layer.
# If requirements.txt doesn't change, pip install is skipped on rebuild.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Stage 4: Copy Application Code ────────────────────────────
COPY monitor.py .
COPY config.json .

# ── Stage 5: Define Entry Point ────────────────────────────────
CMD ["python", "monitor.py"]
