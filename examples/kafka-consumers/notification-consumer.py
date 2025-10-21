#!/usr/bin/env python3
"""
Sample Kafka consumer for NotificationEvent events using Avro deserialization.
This script demonstrates how to consume notification events from the Kafka cluster.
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


class NotificationEventConsumer:
    """Consumer for NotificationEvent events with Avro deserialization."""
    
    def __init__(self, bootstrap_servers: List[str], consumer_group: str, schema_registry_url: str):
        """
        Initialize the notification event consumer.
        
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
        with open('../../schemas/avro/notification-events.avsc', 'r') as f:
            schema_dict = json.load(f)
        self.schema = avro.schema.parse(json.dumps(schema_dict))
        
        # Initialize Kafka consumer
        self.consumer = KafkaConsumer(
            'notification-events',
            bootstrap_servers=bootstrap_servers,
            group_id=consumer_group,
            value_deserializer=self._avro_deserializer,
            key_deserializer=lambda x: x.decode('utf-8') if x else None,
            auto_offset_reset='earliest',
            enable_auto_commit=True,
            auto_commit_interval_ms=1000,
            session_timeout_ms=30000,
            heartbeat_interval_ms=10000,
            max_poll_records=50,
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
    
    def process_notification_event(self, event: Dict) -> bool:
        """
        Process a notification event.
        
        Args:
            event: Notification event payload
            
        Returns:
            True if processed successfully, False otherwise
        """
        try:
            data = event['data']
            
            print(f"Processing notification:")
            print(f"  Event ID: {event['eventId']}")
            print(f"  Event Type: {event['eventType']}")
            print(f"  Recipient: {data['recipientUserId']}")
            print(f"  Actor: @{data['actorUsername']}")
            print(f"  Message: {data['message']}")
            print(f"  Priority: {data['priority']}")
            print(f"  Channels: {', '.join(data['channels'])}")
            print(f"  Timestamp: {event['timestamp']}")
            
            if data.get('relatedTweetId'):
                print(f"  Related Tweet: {data['relatedTweetId']}")
            
            if data.get('deepLinkUrl'):
                print(f"  Deep Link: {data['deepLinkUrl']}")
            
            # Process notification based on type
            notification_type = event['eventType']
            
            if notification_type == 'TWEET_MENTION':
                self._handle_mention_notification(data)
            elif notification_type == 'TWEET_REPLY':
                self._handle_reply_notification(data)
            elif notification_type == 'TWEET_LIKE':
                self._handle_like_notification(data)
            elif notification_type == 'TWEET_RETWEET':
                self._handle_retweet_notification(data)
            elif notification_type == 'NEW_FOLLOWER':
                self._handle_follower_notification(data)
            elif notification_type == 'FOLLOW_REQUEST':
                self._handle_follow_request_notification(data)
            
            # Send notifications through specified channels
            self._send_notifications(data)
            
            return True
            
        except Exception as e:
            print(f"Error processing notification event: {e}")
            return False
    
    def _handle_mention_notification(self, data: Dict):
        """Handle tweet mention notification."""
        print(f"  → Processing mention notification")
        # In a real implementation, this would create a mention notification
        
    def _handle_reply_notification(self, data: Dict):
        """Handle tweet reply notification."""
        print(f"  → Processing reply notification")
        # In a real implementation, this would create a reply notification
        
    def _handle_like_notification(self, data: Dict):
        """Handle tweet like notification."""
        print(f"  → Processing like notification")
        # In a real implementation, this would create a like notification
        
    def _handle_retweet_notification(self, data: Dict):
        """Handle tweet retweet notification."""
        print(f"  → Processing retweet notification")
        # In a real implementation, this would create a retweet notification
        
    def _handle_follower_notification(self, data: Dict):
        """Handle new follower notification."""
        print(f"  → Processing new follower notification")
        # In a real implementation, this would create a follower notification
        
    def _handle_follow_request_notification(self, data: Dict):
        """Handle follow request notification."""
        print(f"  → Processing follow request notification")
        # In a real implementation, this would create a follow request notification
    
    def _send_notifications(self, data: Dict):
        """Send notifications through specified channels."""
        channels = data['channels']
        priority = data['priority']
        
        for channel in channels:
            if channel == 'PUSH':
                self._send_push_notification(data)
            elif channel == 'EMAIL':
                self._send_email_notification(data)
            elif channel == 'SMS':
                self._send_sms_notification(data)
            elif channel == 'IN_APP':
                self._send_in_app_notification(data)
    
    def _send_push_notification(self, data: Dict):
        """Simulate sending push notification."""
        print(f"  📱 Sending push notification to user {data['recipientUserId']}")
        # In a real implementation, this would use Firebase/APNs
        
    def _send_email_notification(self, data: Dict):
        """Simulate sending email notification."""
        print(f"  📧 Sending email notification to user {data['recipientUserId']}")
        # In a real implementation, this would use an email service
        
    def _send_sms_notification(self, data: Dict):
        """Simulate sending SMS notification."""
        print(f"  📱 Sending SMS notification to user {data['recipientUserId']}")
        # In a real implementation, this would use an SMS service
        
    def _send_in_app_notification(self, data: Dict):
        """Simulate sending in-app notification."""
        print(f"  🔔 Sending in-app notification to user {data['recipientUserId']}")
        # In a real implementation, this would update the database
    
    def start_consuming(self):
        """Start consuming notification events."""
        print(f"Starting notification event consumer...")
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
                            print(f"\n--- New Notification Event ---")
                            print(f"Topic: {message.topic}")
                            print(f"Partition: {message.partition}")
                            print(f"Offset: {message.offset}")
                            print(f"Key: {message.key}")
                            
                            # Process the event
                            success = self.process_notification_event(message.value)
                            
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
    """Example usage of the NotificationEventConsumer."""
    
    # Configuration
    bootstrap_servers = ['localhost:9092']  # Update for your environment
    consumer_group = 'notification-service-consumer-group'
    schema_registry_url = 'http://localhost:8081'
    
    # Create and start consumer
    consumer = NotificationEventConsumer(bootstrap_servers, consumer_group, schema_registry_url)
    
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