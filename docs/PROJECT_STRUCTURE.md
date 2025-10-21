# Project Structure

This document outlines the complete directory structure of the Twitter-like microservices architecture project.

## Directory Structure

```
twitter-microservices/
├── .kiro/                              # Kiro specifications
│   └── specs/
│       └── twitter-microservices-architecture/
│           ├── requirements.md         # Project requirements
│           ├── design.md              # Architecture design
│           └── tasks.md               # Implementation tasks
├── services/                          # Microservice implementations
│   ├── user-service/                  # User management service (Node.js)
│   │   ├── Dockerfile
│   │   ├── package.json
│   │   └── src/                       # Source code (to be implemented)
│   ├── tweet-service/                 # Tweet management service (Java)
│   │   ├── Dockerfile
│   │   ├── pom.xml
│   │   └── src/                       # Source code (to be implemented)
│   ├── follow-service/                # Follow relationships service (Go)
│   │   ├── Dockerfile
│   │   ├── go.mod
│   │   └── src/                       # Source code (to be implemented)
│   ├── fanout-service/                # Timeline distribution service (Go)
│   │   ├── Dockerfile
│   │   └── src/                       # Source code (to be implemented)
│   ├── timeline-service/              # Timeline generation service (Python)
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── src/                       # Source code (to be implemented)
│   └── notification-service/          # Notification service (Node.js)
│       ├── Dockerfile
│       └── src/                       # Source code (to be implemented)
├── infrastructure/                    # Infrastructure configurations
│   ├── kafka/                         # Apache Kafka setup
│   │   └── kafka-cluster.yaml
│   ├── databases/                     # Database configurations
│   │   ├── postgres.yaml
│   │   ├── redis.yaml
│   │   └── cassandra.yaml
│   └── monitoring/                    # Observability stack
│       └── prometheus.yaml
├── k8s/                              # Kubernetes manifests
│   ├── namespace.yaml                # Namespace and resource quotas
│   ├── common/                       # Shared configurations
│   │   ├── configmap.yaml           # Common configuration
│   │   ├── secrets.yaml             # Secrets management
│   │   ├── network-policy.yaml      # Network policies
│   │   └── rbac.yaml                # RBAC configuration
│   └── services/                     # Service-specific manifests (to be created)
├── helm/                             # Helm charts
│   └── twitter-microservices/
│       ├── Chart.yaml               # Helm chart metadata
│       ├── values.yaml              # Default values
│       ├── templates/               # Kubernetes templates (to be created)
│       └── charts/                  # Sub-charts (to be created)
├── scripts/                          # Deployment and utility scripts
│   ├── deploy.sh                    # Production deployment script
│   ├── cleanup.sh                   # Cleanup script
│   └── dev-setup.sh                 # Development environment setup
├── docs/                             # Documentation
│   └── PROJECT_STRUCTURE.md         # This file
├── docker-compose.yml                # Local development environment
└── README.md                         # Project overview and setup
```

## Service Architecture

### Core Services
- **user-service** (Node.js/Express + PostgreSQL)
  - User registration, authentication, profile management
  - JWT token generation and validation
  - User relationship data

- **tweet-service** (Java/Spring Boot + Cassandra)
  - Tweet creation, storage, and retrieval
  - Media attachment handling
  - Tweet metadata management

- **follow-service** (Go + PostgreSQL)
  - Follower/following relationship management
  - Social graph operations
  - Relationship analytics

- **fanout-service** (Go + Redis)
  - Timeline distribution using hybrid push/pull model
  - Fan-out algorithm implementation
  - Timeline cache management

- **timeline-service** (Python/FastAPI + Redis)
  - User timeline generation and serving
  - Timeline caching and optimization
  - Pagination and filtering

- **notification-service** (Node.js + PostgreSQL)
  - Push notification management
  - Notification preferences
  - Real-time notification delivery

### Infrastructure Components

#### Message Broker
- **Apache Kafka**: Event streaming platform for service communication
- **Topics**: tweet-created, timeline-update, notification
- **Consumer Groups**: Service-specific event processing

#### Databases
- **PostgreSQL**: User data, relationships, notifications
- **Apache Cassandra**: Tweet storage and retrieval
- **Redis**: Timeline caching, session storage

#### Monitoring & Observability
- **Prometheus**: Metrics collection and alerting
- **Grafana**: Metrics visualization and dashboards
- **Jaeger**: Distributed tracing (to be configured)

#### Container Orchestration
- **Kubernetes**: Container orchestration and management
- **Helm**: Package management and deployment
- **Docker**: Containerization platform

## Development Workflow

### Local Development
1. Run `./scripts/dev-setup.sh` to set up the development environment
2. Use `docker-compose` for local service development
3. Implement services incrementally following the task list

### Production Deployment
1. Build and push Docker images to registry
2. Run `./scripts/deploy.sh` for Kubernetes deployment
3. Monitor services using Prometheus and Grafana

### Testing Strategy
- **Unit Tests**: Service-level testing with mocks
- **Integration Tests**: Database and message broker integration
- **End-to-End Tests**: Complete workflow testing
- **Performance Tests**: Load and stress testing

## Configuration Management

### Environment Variables
- Database connection strings
- Kafka broker addresses
- Redis connection details
- JWT secrets and API keys

### Kubernetes Secrets
- Database credentials
- API keys and tokens
- TLS certificates

### ConfigMaps
- Application configuration
- Feature flags
- Environment-specific settings

## Security Considerations

### Network Security
- Network policies for service isolation
- Service mesh for secure communication
- TLS encryption for external traffic

### Authentication & Authorization
- JWT-based authentication
- RBAC for Kubernetes resources
- Service-to-service authentication

### Data Security
- Encrypted secrets management
- Database encryption at rest
- Secure API endpoints

## Scalability Features

### Horizontal Scaling
- Kubernetes Horizontal Pod Autoscaler
- Database read replicas
- Load balancing across service instances

### Performance Optimization
- Redis caching for frequently accessed data
- Kafka partitioning for parallel processing
- Database indexing and query optimization

### Fault Tolerance
- Circuit breaker patterns
- Retry mechanisms with exponential backoff
- Graceful degradation strategies