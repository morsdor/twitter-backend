#!/usr/bin/env python3
"""
Sample Kafka producer for TweetCreated events using Avro serialization.
This script demonstrates how to publish tweet events to the Kafka cluster.
"""

import json
import uuid
import time
from datetime import datetime
from typing import Dict, List, Optional

from kafka import KafkaProducer
from kafka.errors import KafkaError
import avro.schema
import avro.io
import io


class TweetEventProducer:
    """Producer for TweetCreated events with Avro serialization."""
    
    def __init__(self, bootstrap_servers: List[str], schema_registry_url: str):
        """
        Initialize the tweet event producer.
        
        Args:
            bootstrap_servers: List of Kafka bootstrap servers
            schema_registry_url: URL of the Schema Registry
        """
        self.bootstrap_servers = bootstrap_servers
        self.schema_registry_url = schema_registry_url
        
        # Load Avro schema
        with open('../../schemas/avro/tweet-events.avsc', 'r') as f:
            schema_dict = json.load(f)
        self.schema = avro.schema.parse(json.dumps(schema_dict))
        
        # Initialize Kafka producer
        self.producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=self._avro_serializer,
            key_serializer=lambda x: x.encode('utf-8') if x else None,
            acks='all',  # Wait for all replicas to acknowledge
            retries=3,
            max_in_flight_requests_per_connection=1,
            compression_type='snappy',
            batch_size=16384,
            linger_ms=10,
            buffer_memory=33554432
        )
    
    def _avro_serializer(self, obj: Dict) -> bytes:
        """Serialize object to Avro binary format."""
        writer = avro.io.DatumWriter(self.schema)
        bytes_writer = io.BytesIO()
        encoder = avro.io.BinaryEncoder(bytes_writer)
        writer.write(obj, encoder)
        return bytes_writer.getvalue()
    
    def create_tweet_event(
        self,
        tweet_id: str,
        user_id: str,
        username: str,
        content: str,
        media_urls: Optional[List[str]] = None,
        hashtags: Optional[List[str]] = None,
        mentions: Optional[List[str]] = None,
        reply_to_tweet_id: Optional[str] = None,
        retweet_of_tweet_id: Optional[str] = None,
        location: Optional[Dict] = None
    ) -> Dict:
        """
        Create a TweetCreated event payload.
        
        Args:
            tweet_id: Unique identifier for the tweet
            user_id: ID of the user who created the tweet
            username: Username of the tweet author
            content: Tweet content text
            media_urls: List of media URLs attached to the tweet
            hashtags: List of hashtags in the tweet
            mentions: List of user mentions in the tweet
            reply_to_tweet_id: ID of the tweet this is replying to
            retweet_of_tweet_id: ID of the original tweet if this is a retweet
            location: Geographic location where tweet was created
            
        Returns:
            Dict containing the tweet event payload
        """
        now = int(time.time() * 1000)  # Current timestamp in milliseconds
        
        event = {
            "eventId": str(uuid.uuid4()),
            "eventType": "TweetCreated",
            "timestamp": now,
            "version": "1.0",
            "data": {
                "tweetId": tweet_id,
                "userId": user_id,
                "username": username,
                "content": content,
                "mediaUrls": media_urls or [],
                "hashtags": hashtags or [],
                "mentions": mentions or [],
                "replyToTweetId": reply_to_tweet_id,
                "retweetOfTweetId": retweet_of_tweet_id,
                "location": location,
                "createdAt": now
            }
        }
        
        return event
    
    def publish_tweet_event(self, event: Dict, partition_key: Optional[str] = None) -> bool:
        """
        Publish a tweet event to Kafka.
        
        Args:
            event: Tweet event payload
            partition_key: Optional partition key (defaults to user_id)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Use user_id as partition key if not provided
            key = partition_key or event["data"]["userId"]
            
            # Send the event
            future = self.producer.send(
                topic='tweet-events',
                key=key,
                value=event
            )
            
            # Wait for the send to complete
            record_metadata = future.get(timeout=10)
            
            print(f"Event published successfully:")
            print(f"  Topic: {record_metadata.topic}")
            print(f"  Partition: {record_metadata.partition}")
            print(f"  Offset: {record_metadata.offset}")
            print(f"  Tweet ID: {event['data']['tweetId']}")
            
            return True
            
        except KafkaError as e:
            print(f"Failed to publish event: {e}")
            return False
    
    def close(self):
        """Close the producer and flush any pending messages."""
        self.producer.flush()
        self.producer.close()


def main():
    """Example usage of the TweetEventProducer."""
    
    # Configuration
    bootstrap_servers = ['localhost:9092']  # Update for your environment
    schema_registry_url = 'http://localhost:8081'
    
    # Create producer
    producer = TweetEventProducer(bootstrap_servers, schema_registry_url)
    
    try:
        # Example 1: Simple tweet
        tweet_event = producer.create_tweet_event(
            tweet_id=str(uuid.uuid4()),
            user_id="user123",
            username="johndoe",
            content="Hello, Twitter! This is my first tweet using Kafka and Avro! 🚀"
        )
        producer.publish_tweet_event(tweet_event)
        
        # Example 2: Tweet with hashtags and mentions
        tweet_event = producer.create_tweet_event(
            tweet_id=str(uuid.uuid4()),
            user_id="user456",
            username="janedoe",
            content="Excited to share our new #microservices architecture! Thanks @johndoe for the inspiration!",
            hashtags=["microservices", "kafka", "avro"],
            mentions=["johndoe"]
        )
        producer.publish_tweet_event(tweet_event)
        
        # Example 3: Tweet with media and location
        tweet_event = producer.create_tweet_event(
            tweet_id=str(uuid.uuid4()),
            user_id="user789",
            username="techguru",
            content="Beautiful sunset from the office! 🌅",
            media_urls=["https://example.com/sunset.jpg"],
            location={
                "latitude": 37.7749,
                "longitude": -122.4194,
                "name": "San Francisco, CA"
            }
        )
        producer.publish_tweet_event(tweet_event)
        
        # Example 4: Reply tweet
        original_tweet_id = str(uuid.uuid4())
        reply_tweet_id = str(uuid.uuid4())
        
        # Original tweet
        original_event = producer.create_tweet_event(
            tweet_id=original_tweet_id,
            user_id="user123",
            username="johndoe",
            content="What's everyone's favorite programming language?"
        )
        producer.publish_tweet_event(original_event)
        
        # Reply tweet
        reply_event = producer.create_tweet_event(
            tweet_id=reply_tweet_id,
            user_id="user456",
            username="janedoe",
            content="@johndoe Definitely Python! So versatile and readable.",
            mentions=["johndoe"],
            reply_to_tweet_id=original_tweet_id
        )
        producer.publish_tweet_event(reply_event)
        
        print(f"\nSuccessfully published 4 tweet events!")
        
    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        producer.close()


if __name__ == "__main__":
    main()