#!/usr/bin/env bash
set -euo pipefail
for service in user-service restaurant-service menu-service search-service cart-service order-service payment-service inventory-service delivery-service tracking-service notification-service review-service; do
  docker build -f "src/$service/Dockerfile" -t "quickbite-$service:v1" .
done
docker build -f src/api-gateway/Dockerfile -t quickbite-api-gateway:v1 .
docker build -t quickbite-frontend:v1 src/frontend
