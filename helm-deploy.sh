#!/bin/bash

set -e

echo "=== Staff Management System Helm Deployment ==="

# Setup minikube environment
echo "Setting up minikube environment..."
eval $(minikube docker-env)

# Create namespace
echo "Creating namespace..."
kubectl create namespace myapp --dry-run=client -o yaml | kubectl apply -f -

# Build Docker images (skip if network issues)
echo "Building Docker images..."
if docker pull python:3.11-slim >/dev/null 2>&1; then
  cd api
  docker build -t staff-api:latest .
  cd ../web
  docker build -t staff-web:latest .
  cd ..
else
  echo "Network issues detected, using existing images..."
  eval $(minikube docker-env)
  if ! docker images | grep -q staff-api; then
    echo "ERROR: No existing images found and cannot build new ones"
    exit 1
  fi
fi

# Update Helm dependencies
echo "Updating Helm dependencies..."
cd helm/staff-system
helm dependency update
cd ../..

# Deploy with Helm
echo "Deploying with Helm..."
helm upgrade --install staff-system ./helm/staff-system \
  --namespace myapp \
  --timeout 300s

# Wait for deployments manually
echo "Waiting for deployments..."
kubectl wait --for=condition=ready pod -l app=postgres -n myapp --timeout=120s
kubectl wait --for=condition=available deployment -l app.kubernetes.io/name=backend -n myapp --timeout=120s
kubectl wait --for=condition=available deployment -l app.kubernetes.io/name=frontend -n myapp --timeout=120s

echo "=== Deployment Complete ==="
echo "Web Application: $(minikube service frontend-service --url -n myapp)"
echo "API Service:     $(minikube service employee-service --url -n myapp)"