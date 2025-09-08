# syntax=docker/dockerfile:1

# Base image with Python 3.12
FROM python:3.12-slim

# Prevent Python from buffering stdout/stderr
ENV PYTHONUNBUFFERED=1 \
	PIP_NO_CACHE_DIR=1 \
	PYTHONDONTWRITEBYTECODE=1 \
	STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
	STREAMLIT_SERVER_HEADLESS=true \
	STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
	STREAMLIT_SERVER_PORT=7860

# Set workdir
WORKDIR /app

# System packages (if needed for some wheels)
RUN apt-get update && apt-get install -y --no-install-recommends \
	curl \
	&& rm -rf /var/lib/apt/lists/*

# Copy dependency file first for better caching
COPY requirements.txt ./

# Install Python deps
RUN python -m pip install --upgrade pip \
	&& pip install -r requirements.txt

# Copy application code
COPY . .

# Expose the default port HF Spaces (Docker) expects
EXPOSE 7860

# Healthcheck (optional)
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
	CMD curl -f http://localhost:7860/_stcore/health || exit 1

# Command to launch Streamlit app
CMD ["streamlit", "run", "frontend.py", "--server.port=7860", "--server.address=0.0.0.0"]
