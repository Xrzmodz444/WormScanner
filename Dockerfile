#   Gunakan image Python sebagai dasar
FROM python:3.9-slim

# Install dependencies sistem & tools hacker
RUN apt-get update && apt-get install -y \
    git \
    curl \
    wget \
    sqlmap \
    && rm -rf /var/lib/apt/lists/*

# Install Subfinder & Nuclei (via Go)
COPY --from=golang:1.21-alpine /usr/local/go/ /usr/local/go/
ENV PATH="/usr/local/go/bin:${PATH}"
RUN go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest && \
    go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
ENV PATH="/root/go/bin:${PATH}"

# Setup folder kerja
WORKDIR /app
COPY . .

# Install library Python (Flask, dll)
RUN pip install --no-cache-dir flask gunicorn

# Jalankan aplikasi pake Gunicorn (biar stabil di cloud)
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
