#!/bin/bash

# Twitter Microservices Cleanup Script
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
NAMESPACE="twitter-microservices"
HELM_RELEASE="twitter-microservices"

echo -e "${YELLOW}🧹 Starting Twitter Microservices Cleanup${NC}"

# Check if namespace exists
if ! kubectl get namespace ${NAMESPACE} &> /dev/null; then
    echo -e "${YELLOW}⚠️  Namespace ${NAMESPACE} does not exist${NC}"
    exit 0
fi

# Uninstall Helm release
echo -e "${YELLOW}📦 Uninstalling Helm release...${NC}"
if helm list -n ${NAMESPACE} | grep -q ${HELM_RELEASE}; then
    helm uninstall ${HELM_RELEASE} -n ${NAMESPACE}
    echo -e "${GREEN}✅ Helm release uninstalled${NC}"
else
    echo -e "${YELLOW}⚠️  Helm release ${HELM_RELEASE} not found${NC}"
fi

# Delete infrastructure resources
echo -e "${YELLOW}🗄️  Cleaning up infrastructure resources...${NC}"
kubectl delete -f infrastructure/monitoring/ --ignore-not-found=true
kubectl delete -f infrastructure/kafka/ --ignore-not-found=true
kubectl delete -f infrastructure/databases/ --ignore-not-found=true

# Delete common resources
echo -e "${YELLOW}🏗️  Cleaning up common resources...${NC}"
kubectl delete -f k8s/common/ --ignore-not-found=true

# Delete persistent volume claims
echo -e "${YELLOW}💾 Cleaning up persistent volume claims...${NC}"
kubectl delete pvc --all -n ${NAMESPACE} --ignore-not-found=true

# Delete namespace
echo -e "${YELLOW}🗑️  Deleting namespace...${NC}"
kubectl delete namespace ${NAMESPACE} --ignore-not-found=true

# Wait for namespace deletion
echo -e "${YELLOW}⏳ Waiting for namespace deletion...${NC}"
kubectl wait --for=delete namespace/${NAMESPACE} --timeout=300s || true

echo -e "${GREEN}🎉 Cleanup completed successfully!${NC}"
echo -e "${YELLOW}📝 All resources have been removed from the cluster${NC}"