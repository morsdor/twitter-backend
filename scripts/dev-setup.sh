#!/bin/bash

# Twitter Microservices Development Setup Script (Podman Version)
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Setting up Twitter Microservices Development Environment (Podman)${NC}"

# Check prerequisites
echo -e "${YELLOW}📋 Checking prerequisites...${NC}"

if ! command -v podman &> /dev/null; then
    echo -e "${RED}❌ Podman is not installed${NC}"
    echo -e "${YELLOW}Install with: sudo apt-get install podman (Debian/Ubuntu)${NC}"
    echo -e "${YELLOW}Or: brew install podman (macOS)${NC}"
    exit 1
fi

if ! command -v podman-compose &> /dev/null; then
    echo -e "${RED}❌ Podman Compose is not installed${NC}"
    echo -e "${YELLOW}Install with: pip3 install podman-compose${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Prerequisites check passed${NC}"

# Create necessary directories
echo -e "${YELLOW}📁 Creating necessary directories...${NC}"
mkdir -p services/{user-service,tweet-service,follow-service,fanout-service,timeline-service,notification-service}/src
mkdir -p infrastructure/monitoring/grafana/{dashboards,datasources}
mkdir -p infrastructure/databases/init-scripts
mkdir -p docs
mkdir -p logs

# Start infrastructure services first
echo -e "${YELLOW}🏗️  Starting infrastructure services...${NC}"
podman-compose up -d zookeeper kafka postgres redis cassandra prometheus grafana

# Wait for services to be ready
echo -e "${YELLOW}⏳ Waiting for infrastructure services to be ready...${NC}"
sleep 30

# Check if Kafka is ready
echo -e "${YELLOW}📨 Checking Kafka readiness...${NC}"
until podman-compose exec kafka kafka-topics --bootstrap-server localhost:9092 --list &> /dev/null; do
    echo "Waiting for Kafka to be ready..."
    sleep 5
done

# Create Kafka topics
echo -e "${YELLOW}📝 Creating Kafka topics...${NC}"
podman-compose exec kafka kafka-topics --bootstrap-server localhost:9092 --create --topic tweet-created --partitions 3 --replication-factor 1 --if-not-exists
podman-compose exec kafka kafka-topics --bootstrap-server localhost:9092 --create --topic timeline-update --partitions 3 --replication-factor 1 --if-not-exists
podman-compose exec kafka kafka-topics --bootstrap-server localhost:9092 --create --topic notification --partitions 3 --replication-factor 1 --if-not-exists

# Check if PostgreSQL is ready
echo -e "${YELLOW}🐘 Checking PostgreSQL readiness...${NC}"
until podman-compose exec postgres pg_isready -U twitter_user -d twitter_db &> /dev/null; do
    echo "Waiting for PostgreSQL to be ready..."
    sleep 5
done

# Check if Cassandra is ready
echo -e "${YELLOW}🗄️  Checking Cassandra readiness...${NC}"
until podman-compose exec cassandra cqlsh -e "DESCRIBE KEYSPACES" &> /dev/null; do
    echo "Waiting for Cassandra to be ready..."
    sleep 10
done

# Create Cassandra keyspace
echo -e "${YELLOW}🔑 Creating Cassandra keyspace...${NC}"
podman-compose exec cassandra cqlsh -e "CREATE KEYSPACE IF NOT EXISTS twitter WITH REPLICATION = {'class': 'SimpleStrategy', 'replication_factor': 1};"

echo -e "${GREEN}🎉 Development environment setup completed!${NC}"
echo -e "${YELLOW}📝 Service URLs:${NC}"
echo "  • Kafka: localhost:9092"
echo "  • PostgreSQL: localhost:5432"
echo "  • Redis: localhost:6379"
echo "  • Cassandra: localhost:9042"
echo "  • Prometheus: http://localhost:9090"
echo "  • Grafana: http://localhost:3001 (admin/admin)"
echo ""
echo -e "${YELLOW}🔧 Next Steps:${NC}"
echo "  1. Implement service code in services/ directories"
echo "  2. Start individual services: podman-compose up <service-name>"
echo "  3. View logs: podman-compose logs -f <service-name>"
echo "  4. Stop all services: podman-compose down"
echo ""
echo -e "${YELLOW}🗑️  To clean up:${NC}"
echo "  • podman-compose down -v (removes volumes)"
echo "  • podman system prune (removes unused containers/images)"
echo ""
echo -e "${YELLOW}💡 Podman Tips:${NC}"
echo "  • View running containers: podman ps"
echo "  • View all pods: podman pod ps"
echo "  • Check container logs: podman logs <container-name>"