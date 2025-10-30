#!/bin/bash

# Helm-based scaling script for integration chart

if [ $# -eq 0 ]; then
    echo "Usage: $0 <backend_replicas> [frontend_replicas]"
    echo "Example: $0 3 2"
    echo "Current values:"
    helm get values staff-system -n myapp
    exit 1
fi

BACKEND_REPLICAS=$1
FRONTEND_REPLICAS=${2:-$BACKEND_REPLICAS}

echo "=== Scaling with Helm ==="
echo "Backend replicas: $BACKEND_REPLICAS"
echo "Frontend replicas: $FRONTEND_REPLICAS"

# Scale deployments directly since Helm chart names are different
kubectl scale deployment staff-system-backend --replicas=$BACKEND_REPLICAS -n myapp
kubectl scale deployment staff-system-frontend --replicas=$FRONTEND_REPLICAS -n myapp

# Wait for rollout
kubectl rollout status deployment/staff-system-backend -n myapp
kubectl rollout status deployment/staff-system-frontend -n myapp

echo "=== Scaling Complete ==="
kubectl get pods -n myapp