# Staff Management System

A web-based staff management application built with Python FastAPI and vanilla JavaScript, containerized with Docker and orchestrated using Kubernetes.

## Quick Start

### Prerequisites
```bash
minikube start
```

### Deploy Everything
```bash
./helm-deploy.sh
```

### Access Application
After deployment completes, the script will show the frontend URL. Open it in your browser.

### Scaling
```bash
# Quick scaling with command line
./helm-scale.sh 3 2  # 3 backend, 2 frontend replicas

# Deploy with environment-specific values
helm upgrade --install staff-system ./helm/staff-system -f values-production.yaml -n myapp
```

### Cleanup
```bash
./helm-teardown.sh
```

## Project Structure
```
StaffManagementSystem/
├── api/             # FastAPI backend service
├── web/             # Frontend web application
├── helm/            # Helm charts
│   ├── backend/     # Backend chart
│   ├── frontend/    # Frontend chart
│   └── staff-system/ # Integration chart
├── values-production.yaml  # Production configuration
├── values-development.yaml # Development configuration
├── helm-deploy.sh   # Helm deployment script
├── helm-scale.sh    # Helm scaling script
├── helm-teardown.sh # Helm cleanup script
└── README.md
```

## Features
- **API Layer**: FastAPI framework with PostgreSQL database
- **Web Interface**: Vanilla JavaScript with nginx reverse proxy
- **Data Storage**: PostgreSQL with volume persistence
- **Orchestration**: Kubernetes-based container deployment
- **Network**: Internal service mesh communication

## REST API
- `GET /staff` - Retrieve all staff members
- `GET /staff/{staff_id}` - Fetch individual staff record
- `POST /staff` - Add new staff member
- `PUT /staff/{staff_id}` - Modify existing staff record

## Security Features
- **Kubernetes Secrets**: Database credentials stored securely
- **Environment Variables**: Configuration through env vars
- **Input Validation**: Pydantic models with constraints
- **SQL Injection Protection**: Parameterized queries

## Helm Commands

### Environment-Specific Deployments
```bash
# Development environment (minimal resources)
helm upgrade --install staff-system ./helm/staff-system -f values-development.yaml -n myapp

# Production environment (high availability)
helm upgrade --install staff-system ./helm/staff-system -f values-production.yaml -n myapp

# Custom scaling
helm upgrade staff-system ./helm/staff-system --set backend.replicaCount=5 --set frontend.replicaCount=3 -n myapp
```

### Individual Chart Deployment
```bash
# Deploy only backend
helm install backend ./helm/backend -n myapp

# Deploy only frontend  
helm install frontend ./helm/frontend -n myapp
```