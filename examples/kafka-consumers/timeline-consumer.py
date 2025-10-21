#!/usr/bin/env python3
"""
Sample Kafka consumer for TimelineUpdate events using Avro deserialization.
This script demonstrates how to consume timeline update events from the Kafka cluster.
"""

import json
import signal
import sys
from typing import Dict, List

from kafka import KafkaConsumer
from kafka.errors import KafkaError
import avro.schema
import avro.io
import io


class TimelineUpdateConsumer:
    """Consumer for TimelineUpdate events with Avro deserialization."""
    
    def __init__(self, bootstrap_servers: List[str], consumer_group: str, schema_registry_url: str):
        """
        Initialize the timeline update consumer.
        
        Args:
            bootstrap_servers: List of Kafka bootstrap servers
            consumer_group: Consumer group ID
            schema_registry_url: URL of the Schema Registry
        """
        self.bootstrap_servers = bootstrap_servers
        self.consumer_group = consumer_group
        self.schema_registry_url = schema_registry_url
        self.running = True
        
        # Load Avro schema
        with open('../../schemas/avro/timeline-events.avsc', 'r') as f:
            schema_dict = json.load(f)
        self.schema = avro.schema.parse(json.dumps(schema_dict))
        
        # Initialize Kafka consumer
        self.consumer = KafkaConsumer(
            'timeline-updates',
            bootstrap_servers=bootstrap_servers,
            group_id=consumer_group,
            value_deserializer=self._avro_deserializer,
            key_deserializer=lambda x: x.decode('utf-8') if x else None,
            auto_offset_reset='earliest',
            enable_auto_commit=True,
            auto_commit_interval_ms=1000,
            session_timeout_ms=30000,
            heartbeat_interval_ms=10000,
            max_poll_records=100,
            max_poll_interval_ms=300000
        )
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _avro_deserializer(self, data: bytes) -> Dict:
        """Deserialize Avro binary data to Python dict."""
        if data is None:
            return None
        
        bytes_reader = io.BytesIO(data)
        decoder = avro.io.BinaryDecoder(bytes_reader)
        reader = avro.io.DatumReader(self.schema)
        return reader.read(decoder)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        print(f"\nReceived signal {signum}, shutting down gracefully...")
        self.running = False
    
    def process_timeline_update(self, event: Dict) -> bool:
        """
        Process a timeline update event.
        
        Args:
            event: Timeline update event payload
            
        Returns:
            True if processed successfully, False otherwise
        """
        try:
            data = event['data']
            
            print(f"Processing timeline update:")
            print(f"  Event ID: {event['eventId']}")
            print(f"  User ID: {data['userId']}")
            print(f"  Tweet ID: {data['tweetId']}")
            print(f"  Author: @{data['authorUsername']}")
            print(f"  Action: {data['action']}")
            print(f"  Priority: {data['priority']}")
            print(f"  Fanout Strategy: {data['fanoutStrategy']}")
            print(f"  Tweet Content: {data['tweetContent'][:100]}...")
            print(f"  Timestamp: {event['timestamp']}")
            
            # Simulate timeline update processing
            if data['action'] == 'ADD':
                self._add_to_timeline(data)
            elif data['action'] == 'REMOVE':
                self._remove_from_timeline(data)
            elif data['action'] == 'UPDATE':
                self._update_timeline(data)
            
            return True
            
        except Exception as e:
            print(f"Error processing timeline update: {e}")
            return False
    
    def _add_to_timeline(self, data: Dict):
        """Simulate adding a tweet to user's timeline."""
        print(f"  → Adding tweet {data['tweetId']} to user {data['userId']}'s timeline")
        # In a real implementation, this would update Redis or database
        
    def _remove_from_timeline(self, data: Dict):
        """Simulate removing a tweet from user's timeline."""
        print(f"  → Removing tweet {data['tweetId']} from user {data['userId']}'s timeline")
        # In a real implementation, this would update Redis or database
        
    def _update_timeline(self, data: Dict):
        """Simulate updating a tweet in user's timeline."""
        print(f"  → Updating tweet {data['tweetId']} in user {data['userId']}'s timeline")
        # In a real implementation, this would update Redis or database
    
    def start_consuming(self):
        """Start consuming timeline update events."""
        print(f"Starting timeline update consumer...")
        print(f"Consumer group: {self.consumer_group}")
        print(f"Bootstrap servers: {self.bootstrap_servers}")
        print(f"Subscribed to topics: {list(self.consumer.subscription())}")
        print("Press Ctrl+C to stop\n")
        
        try:
            while self.running:
                # Poll for messages
                message_batch = self.consumer.poll(timeout_ms=1000)
                
                if not message_batch:
                    continue
                
                # Process messages
                for topic_partition, messages in message_batch.items():
                    for message in messages:
                        try:
                            print(f"\n--- New Timeline Update Event ---")
                            print(f"Topic: {message.topic}")
                            print(f"Partition: {message.partition}")
                            print(f"Offset: {message.offset}")
                            print(f"Key: {message.key}")
                            
                            # Process the event
                            success = self.process_timeline_update(message.value)
                            
                            if success:
                                print("✅ Event processed successfully")
                            else:
                                print("❌ Event processing failed")
                                
                        except Exception as e:
                            print(f"Error processing message: {e}")
                            continue
                
        except KafkaError as e:
            print(f"Kafka error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")
        finally:
            self.close()
    
    def close(self):
        """Close the consumer."""
        print("\nClosing consumer...")
        self.consumer.close()
        print("Consumer closed.")


def main():
    """Example usage of the TimelineUpdateConsumer."""
    
    # Configuration
    bootstrap_servers = ['localhost:9092']  # Update for your environment
    consumer_group = 'timeline-service-consumer-group'
    schema_registry_url = 'http://localhost:8081'
    
    # Create and start consumer
    consumer = TimelineUpdateConsumer(bootstrap_servers, consumer_group, schema_registry_url)
    
    try:
        consumer.start_consuming()
    except KeyboardInterrupt:
        print("\nShutdown requested by user")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        consumer.close()


if __name__ == "__main__":
    main()