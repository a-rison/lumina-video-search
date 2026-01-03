# Lumina: Distributed Multimodal Video Search Engine

Lumina is a "Google Search" for CCTV cameras. It processes RTSP video streams in real-time using **Kafka**, describes frames using **Qwen2-VL** (via **vLLM**), and indexes them for semantic search using **Milvus** and **PostgreSQL**.

## Architecture

1.  **Ingestion Service**: Captures frames from RTSP streams and pushes to Apache Kafka.
2.  **Processing Service**: Consumes frames, runs Qwen2-VL inference to generate descriptions, embeds textual descriptions, and syncs data to Postgres (metadata) and Milvus (vectors).
3.  **Search Service**: A gRPC service that accepts natural language queries (e.g., "Person in red hoodie") and retrieves matching video timestamps.

## Tech Stack
-   **Ingestion**: Apache Kafka, Python
-   **Inference**: vLLM, Qwen2-VL (Vision Language Model)
-   **Storage**: Milvus (Vector DB), PostgreSQL (Relational DB)
-   **Communication**: gRPC, Protobuf

## Quick Start
1.  **Start Infrastructure**:
    ```bash
    cd docker
    docker-compose up -d
    ```
2.  **Run Services** (See individual directories for Dockerfiles):
    -   `services/ingestion`
    -   `services/processing`
    -   `services/search`
