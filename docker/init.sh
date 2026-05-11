#!/bin/bash
set -e

# Inicializa o banco de dados
airflow db migrate

# Cria o usuário (o || true garante que não trave se o usuário já existir)
airflow users create \
    --username admin \
    --password admin \
    --firstname admin \
    --lastname admin \
    --role Admin \
    --email admin@email.com || true

# Inicia o scheduler em background
airflow scheduler &

# Inicia o webserver como processo principal
exec airflow webserver
