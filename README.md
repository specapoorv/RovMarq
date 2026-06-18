# ASRE: Agentic System Reliability Engine
### A real-time control and diagnostics platform | React, FastAPI, LangGraph, InfluxDB, SLMs, vLLM, OpenEnv

ASRE is a high-performance framework for monitoring, controlling, and maintaining the reliability of complex distributed systems. While originally developed for the **Anveshak Rover Jade**, ASRE is a system-agnostic engine designed with a thread-safe, decoupled architecture (React/FastAPI) and powered by a local Small Language Model (SLM) agent served with vLLM.

## Key Innovations
*   **Agentic Diagnostics:** Utilizes a **LangGraph** orchestration layer for safe, deterministic tool execution. The agent queries historical **InfluxDB** telemetry to isolate faults and suggest fixes, reducing system recovery time by **4x** without blocking live data streams.
*   **RL-Driven Reliability:** Integrated with a **PyTorch OpenEnv** framework, enabling reinforcement learning-based fine-tuning of reliability policies using simulated system and command data.
*   **High-Throughput Architecture:** Decoupled frontend (React) and backend (FastAPI) with a dedicated telemetry/command pipeline to ensure zero-latency system observation and control.

---

## Engine Architecture
### Core Pillars
#### 1. Single Source of Truth (SSOT)
In a distributed system, state configuration data can easily fall out of sync. ASRE enforces a strict boundary: **Local RAM is the absolute source of truth, but local RAM is only modified when the physical system confirms a change.**

```text
 ┌─────────────────┐        1. Command        ┌─────────────────┐
 │   Control Plane │ ───────────────────────▶ │ Target System   │
 └─────────────────┘                          └────────┬────────┘
          ▲                                            │
          │ 3. True State Update                       │ 2. Direct Feedback
 ┌────────┴────────┐                                   │
 │ Shared RAM SSOT │ ◀─────────────────────────────────┘
 └─────────────────┘
```

#### 2. Unidirectional Data Flow
Data travels in a strict, non-reversible circle.
*   **The Downward Pathway (Commands):** Web routes issue a command toward the target system via a thread-safe queue and instantly return a `202 Accepted` response.
*   **The Upward Pathway (Telemetry):** The system executes the command and publishes reality upward. The engine captures this stream and updates the central RAM state.

---

## System Design Topology

The operational runtime is structured into isolated execution environments (threads) to bypass the Python GIL and maintain real-time responsiveness for high-frequency telemetry:

```text
 ┌────────────────────────────────────────────────────────────────────────────────────────┐
 │                              ASRE BACKEND PROCESS                                      │
 │                                                                                        │
 │  ┌──────────────────────────────────────────────────────────────────────────────────┐  │
 │  │                         SHARED MEMORY ZONE (RAM STORE)                           │  │
 │  │  • Read-Only for Web traffic  • Exclusive Write authority for Telemetry thread   │  │
 │  └──────────────────────────────▲────────────────────▲──────────────────────────────┘  │
 │                                 │                    │                                 │
 │     ┌───────────────────────────┴────┐        ┌──────┴──────────────────────────┐      │
 │     │ THREAD 1: Async Event Loop     │        │ THREAD 3: System Telemetry Thread│      │
 │     ├────────────────────────────────┤        ├─────────────────────────────────┤      │
 │     │ • FastAPI Server (ASGI Engine) │        │ • Inbound Telemetry Worker      │      │
 │     │ • LangGraph Agent Orchestrator │        │ • Exclusive Mutex Write Access  │      │
 │     │ • InfluxDB Time-Series Client  │        └────────────────▲────────────────┘      │
 │     └───────────────┬────────────────┘                        │                        │
 │                     │                                         │                        │
 │                     │ (Thread-Safe Queue)                     │                        │
 │                     ▼                                         │                        │
 │     ┌────────────────────────────────┐                        │ (Inbound Data Stream)  │
 │     │ THREAD 2: System Command Thread│                        │                        │
 │     ├────────────────────────────────┤                        │                        │
 │     │ • Outbound Command Dispatcher  │                        │                        │
 │     └───────────────┬────────────────┘                        │                        │
 └─────────────────────┼─────────────────────────────────────────┼────────────────────────┘
                       │                                         │
                       │ (Outbound Data Stream)                  │
                       ▼                                         │
 ┌───────────────────────────────────────────────────────────────┴────────────────────────┐
 │                                   TARGET SYSTEM                                        │
 └────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## Directory Structure

### `app/core/`
*   **`state.py`**: Global `SystemState` dictionary with Mutex protection and Pydantic validation.

### `app/workers/`
*   **`command_worker.py`**: Actor Pattern worker for outbound system message dispatch.
*   **`telemetry_worker.py`**: Single Writer for updating the global RAM store from inbound data streams.

### `app/api/v1/`
*   **`compute.py`**: Interface for the LangGraph agent and heavy compute offloading.
*   **`telemetry.py`**: High-speed endpoints and WebSocket streams for real-time observability.

### `app/compute/`
*   **`agent_engine.py`**: Houses the LangGraph logic, SLM integration (vLLM), and fault isolation tools.
*   **`local_engine.py`**: Heavy math and data processing offloading via `ProcessPoolExecutor`.

---

## 5. Getting Started

### Installation
```bash
pip install -r requirements.txt
```

### Environment Setup
Create a `.env` file with:
*   `INFLUXDB_URL`, `INFLUXDB_TOKEN`, `INFLUXDB_ORG`, `INFLUXDB_BUCKET`
*   `VLLM_API_KEY`, `VLLM_BASE_URL` (for SLM connectivity)

### Running
```bash
# Start backend
uvicorn app.main:app --port 8000 --reload

# Start frontend (in /frontend)
npm run dev
```

