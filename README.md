# ⚡ Lumina: Distributed Multimodal Video Search Engine

> **"Google Photos" backend for live CCTV streams.**

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)
![Kafka](https://img.shields.io/badge/Apache%20Kafka-Streaming-black)
![Milvus](https://img.shields.io/badge/Milvus-Vector%20DB-00a1ea)
![gRPC](https://img.shields.io/badge/gRPC-High%20Performance-green)

## 📖 Overview

**Lumina** is an event-driven microservices architecture that enables **semantic natural language search** over real-time video streams. Instead of manually reviewing hours of footage, you can simply query: *"A person wearing a red hoodie walking a dog"* and instantly retrieve the exact timestamps and camera IDs.

This project demonstrates a **Flagship Architecture** combining high-performance **GenAI** (Vision-Language Models) with robust **Distributed Systems** engineering.

## 🏗️ System Architecture

Lumina treats video search as a three-stage pipeline: **Ingestion**, **Processing (The Brain)**, and **Retrieval**.

```mermaid
graph LR
    subgraph Data Plane
    RTSP[RTSP Cameras] -->|Frames| Ingest[Ingestion Service]
    Ingest -->|Protobuf/Bytes| Kafka{Apache Kafka}
    Kafka -->|Batch| Worker[Inference Worker]
    end

    subgraph "The Brain (MLOps)"
    Worker -->|Batched Images| vLLM[vLLM Serving Qwen2-VL]
    vLLM -->|Text Desc| Embed[Embedding Model]
    end

    subgraph "Storage & Consistency (Async ETL)"
    Embed -->|Metadata| PG[(PostgreSQL)]
    Embed -->|Vector| Milvus[(Milvus DB)]
    end

    subgraph "Search Plane"
    Client[Client UI] -->|gRPC| Search[Search Service]
    Search -->|ANN Search| Milvus
    Search -->|Hydrate| PG
    end
```

## 🚀 Key Features

-   **🌊 Event-Driven Ingestion**: Uses **Apache Kafka** to ingest diverse RTSP streams, acting as a "shock absorber" to handle traffic bursts without crashing the inference engine.
-   **🧠 SOTA Vision-Language Understanding**: leverages **Qwen2-VL** running on **vLLM**. This uses **PagedAttention** to maximize GPU throughput (simulating L40s performance).
-   **🔍 Semantic Search**: Stores dense vector embeddings in **Milvus** for sub-second approximate nearest neighbor (ANN) retrieval.
-   **⚡ High-Performance RPC**: Internal communication uses **gRPC** with strict **Protobuf** schemas, ensuring type safety and reducing network overhead compared to REST/JSON.
-   **🛡️ Asynchronous Consistency**: Implements a robust ETL workflow to ensure transactional consistency between structured metadata (Postgres) and vector data (Milvus).

## 🛠️ Technology Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Ingestion** | Apache Kafka, Zookeeper | Buffer raw frames, decouple producers from consumers. |
| **Inference** | vLLM, Qwen2-VL, PyTorch | Generate high-fidelity text descriptions of video frames. |
| **Vector DB** | Milvus (Standalone) | Store and index 1024-dimentional frame embeddings. |
| **Metadata DB** | PostgreSQL | Store camera IDs, timestamps, and file paths. |
| **API Layer** | gRPC, Protobuf | High-performance, strongly-typed internal APIs. |
| **Infrastructure** | Docker Compose | Orchestrate the entire distributed stack locally. |

## ⚡ Quick Start

### Prerequisites
-   Docker & Docker Compose
-   Python 3.9+

### 1. Start Support Infrastructure
Launch Kafka, Zookeeper, Milvus, MinIO, Etcd, and Postgres:
```bash
cd docker
docker-compose up -d
```

### 2. Configure Environment
(Optional) Create a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Run Services
Lumina is designed as a set of independent microservices.

**Run Ingestion Service** (Mocks RTSP -> Kafka):
```bash
cd services/ingestion
pip install -r requirements.txt
python main.py
```

**Run Processing Service** (Kafka -> Mock vLLM -> DBs):
```bash
cd services/processing
pip install -r requirements.txt
python main.py
```

**Run Search Service** (gRPC Server):
```bash
cd services/search
pip install -r requirements.txt
python main.py
```

## 🧠 Engineering Deep Dive

### Why Kafka?
Directly processing streams couples the ingestion rate to the inference rate. If cameras produce frames faster than the GPU can process them, data is lost. Kafka creates **backpressure**, effectively decoupling the edge devices from the heavy compute layer.

### Why vLLM?
Standard HuggingFace inference is sequential and memory-heavy. vLLM's **PagedAttention** algorithm allows for continuous batching and efficient memory management, significantly increasing the frames-per-second (FPS) throughput on the same hardware.

### Why separate Vector and Relational DBs?
While some DBs offer hybrid solutions, separating them allows for independent scaling. We use **Milvus** strictly for ANN search efficiency and **Postgres** for reliable, ACID-compliant metadata storage. The Async ETL pipeline ensures these two verifyable sources of truth remain in sync.
