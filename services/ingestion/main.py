import time
import json
import logging
from kafka import KafkaProducer

# Configuration
KAFKA_BOOTSTRAP_SERVERS = 'localhost:9092' # Use 'kafka:9092' in Docker
TOPIC_NAME = 'video-frames'

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    # Wait for Kafka to be ready (in real app, use a retry loop)
    # This mock simple loop simulates RTSP capture
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        value_serializer=lambda v: json.dumps(v).encode('utf-8')
    )
    
    logger.info("Ingestion Service Started. Pushing to Kafka...")

    camera_ids = ["CAM-01", "CAM-02", "CAM-03"]
    
    try:
        while True:
            for cam in camera_ids:
                # Mock frame data
                data = {
                    "camera_id": cam,
                    "timestamp": time.time(),
                    "frame_path": f"/tmp/frames/{cam}_{int(time.time())}.jpg",
                    # In real app, bytes or S3 URL would go here
                    "encoding": "mock_jpg"
                }
                
                producer.send(TOPIC_NAME, data)
                logger.info(f"Sent frame for {cam}")
            
            time.sleep(1) # Simulate 1 FPS
            
    except KeyboardInterrupt:
        logger.info("Stopping Ingestion Service")
    except Exception as e:
        logger.error(f"Error: {e}")
    finally:
        producer.close()

if __name__ == "__main__":
    main()
