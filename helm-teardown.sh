#!/bin/bash

echo "=== Helm Cleanup ==="
helm uninstall staff-system -n myapp
kubectl delete namespace myapp --ignore-not-found=true
echo "Cleanup complete"