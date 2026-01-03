import json
import logging
import time
from kafka import KafkaConsumer
import psycopg2
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, Utility

# Configuration
KAFKA_BOOTSTRAP_SERVERS = 'localhost:9092'
TOPIC_NAME = 'video-frames'
POSTGRES_DSN = "dbname=lumina_db user=lumina password=password host=localhost"
MILVUS_HOST = 'localhost'
MILVUS_PORT = '19530'

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def connect_db():
    # Postgres
    conn = psycopg2.connect(POSTGRES_DSN)
    # Milvus
    connections.connect("default", host=MILVUS_HOST, port=MILVUS_PORT)
    return conn

def setup_milvus():
    collection_name = "video_embeddings"
    if Utility.has_collection(collection_name):
        return Collection(collection_name)
    
    fields = [
        FieldSchema(name="row_id", dtype=DataType.INT64, is_primary=True, auto_id=False),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=128) # Mock dim
    ]
    schema = CollectionSchema(fields, "Video embeddings")
    collection = Collection(collection_name, schema)
    # Build index
    index_params = {"index_type": "IVF_FLAT", "metric_type": "L2", "params": {"nlist": 128}}
    collection.create_index(field_name="embedding", index_params=index_params)
    collection.load()
    return collection

def process_frame(frame_data):
    # Mock VLM Inference (Qwen2-VL)
    description = f"A description of frame from {frame_data['camera_id']} at {frame_data['timestamp']}"
    
    # Mock Embedding (Text -> Vector)
    # In reality, use an embedding model here
    import random
    vector = [random.random() for _ in range(128)]
    
    return description, vector

def main():
    logger.info("Processing Service Started...")
    
    # In a real app, you'd want robust connection handling
    # conn = connect_db()
    # milvus_col = setup_milvus()
    
    consumer = KafkaConsumer(
        TOPIC_NAME,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
        group_id='processing-group'
    )
    
    for message in consumer:
        frame_data = message.value
        logger.info(f"Received frame: {frame_data}")
        
        description, vector = process_frame(frame_data)
        
        # Async ETL Transaction Logic would go here
        # 1. Insert into Postgres -> Get ID
        # cur = conn.cursor()
        # cur.execute("INSERT INTO videos (...) VALUES (...) RETURNING id")
        # row_id = cur.fetchone()[0]
        # conn.commit()
        
        # 2. Insert into Milvus
        # milvus_col.insert([[row_id], [vector]])
        
        logger.info(f"Processed frame. Desc: {description[:30]}...")

if __name__ == "__main__":
    main()
