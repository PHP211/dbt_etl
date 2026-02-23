FROM astrocrpublic.azurecr.io/runtime:3.1-12

USER root

# 1. Cài system deps + unixODBC
RUN apt-get update && apt-get install -y \
    build-essential \
    python3-dev \
    gcc \
    g++ \
    unixodbc \
    unixodbc-dev \
    curl \
    gnupg \
    apt-transport-https \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# 2. Add Microsoft repo + cài ODBC Driver 18 for SQL Server
RUN curl https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > /usr/share/keyrings/microsoft.gpg \
    && echo "deb [arch=amd64 signed-by=/usr/share/keyrings/microsoft.gpg] https://packages.microsoft.com/ubuntu/22.04/prod jammy main" \
        > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql18 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

USER astro

# 3. Tạo venv cho dbt
RUN python -m venv /usr/local/airflow/dbt_venv

# 4. Upgrade pip
RUN /usr/local/airflow/dbt_venv/bin/pip install --upgrade pip setuptools wheel

# 5. Cài dbt + cosmos
RUN /usr/local/airflow/dbt_venv/bin/pip install --no-cache-dir \
    dbt-core \
    dbt-snowflake \
    astronomer-cosmos
