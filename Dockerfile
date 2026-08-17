# Multi-stage build for optimized production image
FROM python:3.11-slim as builder

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    make \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir dnspython python-whois cryptography

# Production stage
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Create app user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Install runtime dependencies including Playwright system dependencies
# Adding WHOIS and DNS utilities for enhanced email finding
RUN apt-get update && apt-get install -y \
    libpq5 \
    curl \
    wget \
    gnupg \
    ca-certificates \
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libatspi2.0-0 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libwayland-client0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxkbcommon0 \
    libxrandr2 \
    xdg-utils \
    # NEW DEPENDENCIES FOR ENHANCED EMAIL FINDING
    whois \
    dnsutils \
    openssl \
    # procps provides pgrep, used by the beat role's healthcheck
    procps \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy Python dependencies from builder (BEFORE installing Playwright)
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY . .

# Make start script executable and create necessary directories
RUN chmod +x /app/start.sh /app/healthcheck.sh && \
    mkdir -p /app/logs /app/uploads && \
    chown -R appuser:appuser /app

# Install Playwright browsers as root (before switching to appuser)
# Use PLAYWRIGHT_BROWSERS_PATH to install in a shared location
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
# Set email finding enhancement environment variables
ENV EMAIL_FINDING_ENHANCED=true \
    WHOIS_MINING_ENABLED=true \
    DNS_MINING_ENABLED=true \
    SOCIAL_MEDIA_MINING_ENABLED=true \
    DIRECTORY_MINING_ENABLED=true
    
RUN playwright install --with-deps chromium && \
    chmod -R 755 /ms-playwright

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8000

# Health check. Role-aware: a worker or beat container has no HTTP endpoint,
# so probing /health there would mark it unhealthy forever.
HEALTHCHECK --interval=30s --timeout=15s --start-period=60s --retries=3 \
    CMD ["/app/healthcheck.sh"]

# Run the application with migrations
# start.sh runs database migrations first, then starts uvicorn
# Using 1 worker to reduce memory usage on Render Starter (512MB limit)
# For production with more RAM, increase --workers to 2-4
# Add comment about enhanced email finding
# This container now includes support for:
# - WHOIS record mining
# - DNS TXT record mining
# - SSL certificate mining
# - Social media mining
# - Business directory mining
CMD ["/app/start.sh"]
