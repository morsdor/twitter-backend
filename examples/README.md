# Kafka Event Examples

This directory contains sample Kafka producers and consumers that demonstrate how to work with the Twitter microservices event system using Avro serialization.

## Prerequisites

1. **Python 3.8+** installed
2. **Kafka cluster** running (see `../infrastructure/kafka/` for deployment)
3. **Schema Registry** running (see `../infrastructure/kafka/schema-registry.yaml`)

## Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure Kafka cluster is running:
```bash
# If using Kubernetes
kubectl get pods -n twitter-microservices | grep kafka

# If using Docker Compose
docker-compose ps kafka
```

3. Verify Schema Registry is accessible:
```bash
curl http://localhost:8081/subjects
```

## Available Examples

### Producers

#### Tweet Producer (`kafka-producers/tweet-producer.py`)
Demonstrates how to publish `TweetCreated` events to the `tweet-events` topic.

**Usage:**
```bash
cd kafka-producers
python tweet-producer.py
```

**Features:**
- Avro serialization using the TweetCreated schema
- Proper partitioning by user ID
- Error handling and retries
- Examples of different tweet types (simple, with media, replies, etc.)

### Consumers

#### Timeline Consumer (`kafka-consumers/timeline-consumer.py`)
Demonstrates how to consume `TimelineUpdate` events from the `timeline-updates` topic.

**Usage:**
```bash
cd kafka-consumers
python timeline-consumer.py
```

**Features:**
- Avro deserialization using the TimelineUpdate schema
- Consumer group management
- Graceful shutdown handling
- Simulated timeline update processing

#### Notification Consumer (`kafka-consumers/notification-consumer.py`)
Demonstrates how to consume `NotificationEvent` events from the `notification-events` topic.

**Usage:**
```bash
cd kafka-consumers
python notification-consumer.py
```

**Features:**
- Avro deserialization using the NotificationEvent schema
- Multiple notification type handling
- Multi-channel notification delivery simulation
- Priority-based processing

## Configuration

### Environment Variables

You can override default configuration using environment variables:

```bash
# Kafka configuration
export KAFKA_BOOTSTRAP_SERVERS="localhost:9092"
export SCHEMA_REGISTRY_URL="http://localhost:8081"

# Consumer configuration
export CONSUMER_GROUP_ID="my-consumer-group"
export AUTO_OFFSET_RESET="earliest"

# Producer configuration
export PRODUCER_ACKS="all"
export PRODUCER_RETRIES="3"
```

### Kubernetes Port Forwarding

If running in Kubernetes, you may need to port-forward to access Kafka and Schema Registry:

```bash
# Port forward Kafka
kubectl port-forward -n twitter-microservices svc/kafka-service 9092:9092

# Port forward Schema Registry
kubectl port-forward -n twitter-microservices svc/schema-registry-service 8081:8081
```

## Event Schemas

The examples use the following Avro schemas located in `../schemas/avro/`:

- `tweet-events.avsc` - TweetCreated events
- `timeline-events.avsc` - TimelineUpdate events
- `notification-events.avsc` - NotificationEvent events
- `follow-events.avsc` - FollowEvent events
- `user-events.avsc` - UserEvent events

## Testing the Flow

To test the complete event flow:

1. **Start consumers** in separate terminals:
```bash
# Terminal 1: Timeline consumer
python kafka-consumers/timeline-consumer.py

# Terminal 2: Notification consumer
python kafka-consumers/notification-consumer.py
```

2. **Run the tweet producer**:
```bash
python kafka-producers/tweet-producer.py
```

3. **Observe the events** being processed by the consumers.

## Monitoring

### Kafka Topics
List all topics:
```bash
kafka-topics --bootstrap-server localhost:9092 --list
```

Describe a topic:
```bash
kafka-topics --bootstrap-server localhost:9092 --describe --topic tweet-events
```

### Consumer Groups
List consumer groups:
```bash
kafka-consumer-groups --bootstrap-server localhost:9092 --list
```

Check consumer group status:
```bash
kafka-consumer-groups --bootstrap-server localhost:9092 --describe --group timeline-service-consumer-group
```

### Schema Registry
List registered schemas:
```bash
curl http://localhost:8081/subjects
```

Get schema details:
```bash
curl http://localhost:8081/subjects/tweet-events-value/versions/latest
```

## Troubleshooting

### Common Issues

1. **Connection refused**: Ensure Kafka and Schema Registry are running and accessible.

2. **Schema not found**: Verify schemas are registered in Schema Registry.

3. **Serialization errors**: Check that your event data matches the Avro schema.

4. **Consumer lag**: Monitor consumer group lag and scale consumers if needed.

### Debug Mode

Enable debug logging by setting the environment variable:
```bash
export KAFKA_DEBUG=true
```

### Health Checks

Check Kafka cluster health:
```bash
kafka-broker-api-versions --bootstrap-server localhost:9092
```

Check Schema Registry health:
```bash
curl http://localhost:8081/
```

## Production Considerations

When adapting these examples for production:

1. **Security**: Implement SSL/SASL authentication
2. **Monitoring**: Add metrics and alerting
3. **Error Handling**: Implement dead letter queues
4. **Performance**: Tune batch sizes and timeouts
5. **Schema Evolution**: Plan for backward/forward compatibility
6. **Resource Management**: Set appropriate memory and CPU limits