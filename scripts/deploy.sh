#!/bin/bash

# Twitter Microservices Deployment Script
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
NAMESPACE="twitter-microservices"
HELM_RELEASE="twitter-microservices"

echo -e "${GREEN}🚀 Starting Twitter Microservices Deployment${NC}"

# Check prerequisites
echo -e "${YELLOW}📋 Checking prerequisites...${NC}"

if ! command -v kubectl &> /dev/null; then
    echo -e "${RED}❌ kubectl is not installed${NC}"
    exit 1
fi

if ! command -v helm &> /dev/null; then
    echo -e "${RED}❌ Helm is not installed${NC}"
    exit 1
fi

if ! kubectl cluster-info &> /dev/null; then
    echo -e "${RED}❌ Cannot connect to Kubernetes cluster${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Prerequisites check passed${NC}"

# Create namespace and common resources
echo -e "${YELLOW}🏗️  Creating namespace and common resources...${NC}"
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/common/

# Wait for namespace to be ready
kubectl wait --for=condition=Ready namespace/${NAMESPACE} --timeout=60s

# Deploy infrastructure services
echo -e "${YELLOW}🗄️  Deploying infrastructure services...${NC}"

# Deploy databases
echo "  📊 Deploying databases..."
kubectl apply -f infrastructure/databases/
kubectl wait --for=condition=Ready pod -l app=postgres -n ${NAMESPACE} --timeout=300s
kubectl wait --for=condition=Ready pod -l app=redis -n ${NAMESPACE} --timeout=300s
kubectl wait --for=condition=Ready pod -l app=cassandra -n ${NAMESPACE} --timeout=600s

# Deploy Kafka
echo "  📨 Deploying Kafka..."
kubectl apply -f infrastructure/kafka/
kubectl wait --for=condition=Ready pod -l app=kafka -n ${NAMESPACE} --timeout=300s

# Deploy monitoring
echo "  📈 Deploying monitoring stack..."
kubectl apply -f infrastructure/monitoring/
kubectl wait --for=condition=Ready pod -l app=prometheus -n ${NAMESPACE} --timeout=300s

# Deploy services using Helm
echo -e "${YELLOW}🎯 Deploying microservices with Helm...${NC}"
helm upgrade --install ${HELM_RELEASE} ./helm/twitter-microservices \
    --namespace ${NAMESPACE} \
    --wait \
    --timeout=600s

# Verify deployment
echo -e "${YELLOW}🔍 Verifying deployment...${NC}"
kubectl get pods -n ${NAMESPACE}

# Check service health
echo -e "${YELLOW}🏥 Checking service health...${NC}"
kubectl get services -n ${NAMESPACE}

# Display access information
echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
echo -e "${YELLOW}📝 Access Information:${NC}"
echo "  • Namespace: ${NAMESPACE}"
echo "  • Helm Release: ${HELM_RELEASE}"
echo ""
echo -e "${YELLOW}🔧 Useful Commands:${NC}"
echo "  • View pods: kubectl get pods -n ${NAMESPACE}"
echo "  • View services: kubectl get services -n ${NAMESPACE}"
echo "  • View logs: kubectl logs -f <pod-name> -n ${NAMESPACE}"
echo "  • Port forward: kubectl port-forward service/<service-name> <local-port>:<service-port> -n ${NAMESPACE}"
echo ""
echo -e "${YELLOW}🗑️  To uninstall:${NC}"
echo "  • helm uninstall ${HELM_RELEASE} -n ${NAMESPACE}"
echo "  • kubectl delete namespace ${NAMESPACE}"