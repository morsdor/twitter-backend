# Twitter-like Microservices Architecture Design

## Overview

This design outlines a comprehensive Twitter-like microservices architecture that demonstrates industry best practices for building scalable, fault-tolerant, and high-performance social media backends. The system follows event-driven architecture patterns with a focus on the complete tweet lifecycle - from creation to consumption.

### Key Design Principles
- **Microservices Architecture**: Each service owns its data and business logic
- **Event-Driven Communication**: Asynchronous messaging via Kafka
- **Polyglot Persistence**: Right database for each service's needs
- **Cloud-Native Deployment**: Kubernetes with Helm charts
- **High Availability**: Multi-AZ deployment with fault tolerance
- **Performance Optimization**: Fan-out approach for timeline generation
- **Observability**: Comprehensive monitoring and logging

## Architecture

### System Overview

```mermaid
graph TB
    subgraph "Client Layer"
        WEB[Web App]
        MOBILE[Mobile App]
    end
    
    subgraph "API Gateway Layer"
        GATEWAY[API Gateway/Ingress]
    end
    
    subgraph "Core Services"
        USER[User Service]
        TWEET[Tweet Service]
        TIMELINE[Timeline Service]
        FANOUT[Fan-out Service]
        FOLLOW[Follow Service]
        NOTIFICATION[Notification Service]
    end
    
    subgraph "Infrastructure Services"
        AUTH[Auth Service]
        MEDIA[Media Service]
        SEARCH[Search Service]
    end
    
    subgraph "Message Broker"
        KAFKA[Kafka Cluster]
    end
    
    subgraph "Data Layer"
        POSTGRES[(PostgreSQL)]
        REDIS[(Redis)]
        CASSANDRA[(Cassandra)]
        ELASTICSEARCH[(Elasticsearch)]
        S3[(Object Storage)]
    end
    
    WEB --> GATEWAY
    MOBILE --> GATEWAY
    GATEWAY --> USER
    GATEWAY --> TWEET
    GATEWAY --> TIMELINE
    GATEWAY --> FOLLOW
    
    TWEET --> KAFKA
    FANOUT --> KAFKA
    TIMELINE --> KAFKA
    NOTIFICATION --> KAFKA
    
    USER --> POSTGRES
    TWEET --> CASSANDRA
    TIMELINE --> REDIS
    FOLLOW --> POSTGRES
    SEARCH --> ELASTICSEARCH
    MEDIA --> S3
```

### Tweet Flow Architecture

```mermaid
sequenceDiagram
    participant U as User
    participant API as API Gateway
    participant TS as Tweet Service
    participant K as Kafka
    participant FS as Fan-out Service
    participant TLS as Timeline Service
    participant NS as Notification Service
    
    U->>API: POST /tweets
    API->>TS: Create Tweet
    TS->>TS: Store in Cassandra
    TS->>K: Publish TweetCreated Event
    TS->>API: Tweet Created Response
    API->>U: 201 Created
    
    K->>FS: TweetCreated Event
    FS->>FS: Get Followers
    FS->>K: Publish TimelineUpdate Events
    
    K->>TLS: TimelineUpdate Event
    TLS->>TLS: Update User Timelines (Redis)
    
    K->>NS: TweetCreated Event
    NS->>NS: Send Push Notifications
```

## Components and Interfaces

### 1. API Gateway
**Technology**: Kong/Istio Gateway
**Purpose**: Single entry point, rate limiting, authentication, routing

**Configuration**:
- Rate limiting: 1000 requests/minute per user
- Authentication: JWT token validation
- Load balancing: Round-robin with health checks
- SSL termination and mutual TLS

### 2. User Service
**Technology**: Node.js/Express + PostgreSQL
**Purpose**: User management, profiles, authentication

**Database Schema**:
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    profile_image_url TEXT,
    bio TEXT,
    follower_count INTEGER DEFAULT 0,
    following_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**API Endpoints**:
- `GET /users/{id}` - Get user profile
- `PUT /users/{id}` - Update user profile
- `POST /users` - Create user account

### 3. Tweet Service
**Technology**: Java/Spring Boot + Cassandra
**Purpose**: Tweet creation, storage, and retrieval

**Database Schema** (Cassandra):
```cql
CREATE TABLE tweets (
    tweet_id UUID PRIMARY KEY,
    user_id UUID,
    content TEXT,
    media_urls LIST<TEXT>,
    hashtags SET<TEXT>,
    mentions SET<TEXT>,
    reply_to_tweet_id UUID,
    retweet_count INT,
    like_count INT,
    created_at TIMESTAMP
);

CREATE TABLE user_tweets (
    user_id UUID,
    tweet_id UUID,
    created_at TIMESTAMP,
    PRIMARY KEY (user_id, created_at, tweet_id)
) WITH CLUSTERING ORDER BY (created_at DESC);
```

**API Endpoints**:
- `POST /tweets` - Create new tweet
- `GET /tweets/{id}` - Get tweet by ID
- `GET /users/{id}/tweets` - Get user's tweets
- `DELETE /tweets/{id}` - Delete tweet

### 4. Follow Service
**Technology**: Go + PostgreSQL
**Purpose**: Manage follower/following relationships

**Database Schema**:
```sql
CREATE TABLE follows (
    follower_id UUID,
    following_id UUID,
    created_at TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (follower_id, following_id)
);

CREATE INDEX idx_follows_following ON follows(following_id);
```

### 5. Fan-out Service
**Technology**: Go + Redis
**Purpose**: Distribute tweets to follower timelines using push model

**Fan-out Strategy**:
- **Push Model**: For users with < 1M followers
- **Pull Model**: For celebrity users with > 1M followers
- **Hybrid Model**: Combination based on user activity

### 6. Timeline Service
**Technology**: Python/FastAPI + Redis
**Purpose**: Generate and serve user timelines

**Data Structure** (Redis):
```
timeline:{user_id} -> Sorted Set (score: timestamp, value: tweet_id)
home_timeline:{user_id} -> Sorted Set (last 1000 tweets)
```

### 7. Notification Service
**Technology**: Node.js + PostgreSQL + Redis
**Purpose**: Handle push notifications and in-app notifications

## Data Models

### Event Schemas (Kafka)

**TweetCreated Event**:
```json
{
  "eventType": "TweetCreated",
  "timestamp": "2024-01-01T12:00:00Z",
  "data": {
    "tweetId": "uuid",
    "userId": "uuid",
    "content": "string",
    "mediaUrls": ["string"],
    "hashtags": ["string"],
    "mentions": ["string"]
  }
}
```

**TimelineUpdate Event**:
```json
{
  "eventType": "TimelineUpdate",
  "timestamp": "2024-01-01T12:00:00Z",
  "data": {
    "userId": "uuid",
    "tweetId": "uuid",
    "action": "add|remove"
  }
}
```

### Database Selection Rationale

- **PostgreSQL**: User Service, Follow Service (ACID compliance for user data)
- **Cassandra**: Tweet Service (High write throughput, time-series data)
- **Redis**: Timeline Service, Caching (Fast read access, sorted sets)
- **Elasticsearch**: Search Service (Full-text search capabilities)
- **S3**: Media Service (Object storage for images/videos)

## Error Handling

### Circuit Breaker Pattern
- **Implementation**: Hystrix/Resilience4j
- **Thresholds**: 50% failure rate over 10 requests
- **Timeout**: 5 seconds for external calls
- **Fallback**: Cached data or graceful degradation

### Retry Mechanisms
- **Exponential Backoff**: 100ms, 200ms, 400ms, 800ms
- **Max Retries**: 3 attempts
- **Jitter**: Random delay to prevent thundering herd

### Dead Letter Queues
- **Kafka DLQ**: Failed message processing
- **Retention**: 7 days for investigation
- **Alerting**: Slack/PagerDuty integration

### Graceful Degradation
- **Timeline Service**: Serve cached timelines if fan-out fails
- **Search Service**: Return empty results if Elasticsearch is down
- **Media Service**: Show placeholder images if S3 is unavailable

## Testing Strategy

### Unit Testing
- **Coverage**: Minimum 80% code coverage
- **Tools**: JUnit (Java), Jest (Node.js), pytest (Python), Go test
- **Mocking**: Database and external service calls

### Integration Testing
- **Database Testing**: Testcontainers for real database instances
- **Message Testing**: Embedded Kafka for event testing
- **API Testing**: Contract testing with Pact

### End-to-End Testing
- **Scenarios**: Complete tweet creation and timeline update flow
- **Tools**: Cypress for API testing
- **Environment**: Dedicated testing Kubernetes namespace

### Performance Testing
- **Load Testing**: JMeter/k6 for API endpoints
- **Stress Testing**: Kafka producer/consumer throughput
- **Chaos Engineering**: Chaos Monkey for fault injection

### Monitoring and Observability
- **Metrics**: Prometheus + Grafana
- **Logging**: ELK Stack (Elasticsearch, Logstash, Kibana)
- **Tracing**: Jaeger for distributed tracing
- **Alerting**: AlertManager + PagerDuty

### Key Metrics to Monitor
- **API Latency**: p95, p99 response times
- **Throughput**: Requests per second
- **Error Rates**: 4xx, 5xx error percentages
- **Kafka Lag**: Consumer group lag
- **Database Performance**: Connection pool usage, query times
- **Cache Hit Rates**: Redis cache effectiveness