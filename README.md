# Twitter-like Microservices Architecture

A comprehensive learning resource for building a Twitter-like microservices architecture using modern cloud-native technologies.

## Architecture Overview

This project demonstrates a complete microservices architecture for a social media platform, showcasing:

- **Event-driven architecture** with Apache Kafka
- **Polyglot persistence** with PostgreSQL, Cassandra, and Redis
- **Container orchestration** with Kubernetes
- **Service mesh** capabilities with Istio
- **Observability** with Prometheus, Grafana, and Jaeger
- **High availability** and fault tolerance patterns

## Services

### Core Services
- **User Service** (Node.js) - User management and authentication
- **Tweet Service** (Java/Spring Boot) - Tweet creation and storage
- **Follow Service** (Go) - Follower/following relationships
- **Fan-out Service** (Go) - Timeline distribution with hybrid push/pull
- **Timeline Service** (Python/FastAPI) - Timeline generation and caching
- **Notification Service** (Node.js) - Push notifications and alerts

### Infrastructure Services
- **API Gateway** - Kong/Istio for routing and security
- **Message Broker** - Apache Kafka for event streaming
- **Databases** - PostgreSQL, Cassandra, Redis
- **Monitoring** - Prometheus, Grafana, Jaeger
- **Service Mesh** - Istio for security and observability

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Kubernetes cluster (minikube, kind, or cloud provider)
- Helm 3.x
- kubectl

### Deployment

1. **Create namespace and common resources:**
   ```bash
   kubectl apply -f k8s/namespace.yaml
   kubectl apply -f k8s/common/
   ```

2. **Deploy infrastructure services:**
   ```bash
   kubectl apply -f infrastructure/databases/
   kubectl apply -f infrastructure/kafka/
   kubectl apply -f infrastructure/monitoring/
   ```

3. **Deploy using Helm:**
   ```bash
   helm install twitter-microservices ./helm/twitter-microservices
   ```

4. **Verify deployment:**
   ```bash
   kubectl get pods -n twitter-microservices
   ```

## Project Structure

```
├── services/                 # Microservice source code
│   ├── user-service/        # User management service
│   ├── tweet-service/       # Tweet creation and storage
│   ├── follow-service/      # Follower relationships
│   ├── fanout-service/      # Timeline distribution
│   ├── timeline-service/    # Timeline generation
│   └── notification-service/ # Push notifications
├── infrastructure/          # Infrastructure configurations
│   ├── kafka/              # Kafka cluster setup
│   ├── databases/          # Database configurations
│   └── monitoring/         # Observability stack
├── k8s/                    # Kubernetes manifests
│   ├── common/             # Shared configurations
│   └── services/           # Service-specific manifests
├── helm/                   # Helm charts
│   └── twitter-microservices/
├── docs/                   # Documentation
└── scripts/                # Deployment and utility scripts
```

## Technology Stack

- **Languages**: Node.js, Java, Go, Python
- **Frameworks**: Express, Spring Boot, FastAPI
- **Databases**: PostgreSQL, Apache Cassandra, Redis
- **Message Broker**: Apache Kafka
- **Container Platform**: Docker, Kubernetes
- **Service Mesh**: Istio
- **Monitoring**: Prometheus, Grafana, Jaeger
- **Package Manager**: Helm

## Learning Objectives

This project helps you understand:

1. **Microservices Design Patterns**
   - Service decomposition
   - Database per service
   - API Gateway pattern
   - Circuit breaker pattern

2. **Event-Driven Architecture**
   - Event sourcing
   - CQRS (Command Query Responsibility Segregation)
   - Saga pattern for distributed transactions

3. **Scalability Patterns**
   - Horizontal scaling
   - Load balancing
   - Caching strategies
   - Fan-out approach for social media

4. **Reliability Patterns**
   - Health checks
   - Graceful degradation
   - Bulkhead pattern
   - Timeout and retry mechanisms

5. **Observability**
   - Distributed tracing
   - Metrics collection
   - Centralized logging
   - Alerting and monitoring

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For questions and support, please open an issue in the GitHub repository.