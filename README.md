# Smart request / order routing algorithm

## Overview
This project implements a generic, dynamic routing algorithm designed to assign incoming requests (example: tech support tickets, distributed jobs) to the most optimal available agent. 

## System operation & routing logic
Instead of basic round routing, this algorithm uses a **weighted scoring system** coupled with a **max-heap (priority queue)** to achieve highly efficient O(log n) performance when fetching the best agent possible.

When a request is sent to the system, the algorithm calculates a compatibility score for every available agent based on following three configurable parameters:
1. **Skill match (Weight: 10.0):** Calculates the intersection percentage between the ticket's required skills and the agent's known skills.
2. **Experience (Weight: 2.0):** Rewards agents who have historically resolved tickets in the same category.
3. **Availability / Load (weight: 5.0):** Acts as a load balancing penalty. Agents with higher active ticket counts have their scores reduced to prevent bottlenecking. Unavailable agents are filtered out entirely.

The agents are pushed into a max-heap, and the agent with the highest resulting score is popped and assigned the task, instantly incrementing their active load.

## Tech Stack
* **Python 3**
* **FastAPI:** Provides high-performance, asynchronous REST endpoints.
* **Pydantic:** Enforces strict data validation for incoming request payloads.
* **heapq:** Native Python library utilized for the underlying 'Priority Queue logic'.



## Code explanation (optional detailed deep dive)

### 1. Data layer (`models.py`)
This file creates the foundational data structures using Pydantic, ensuring strict type safety and automatic JSON validation for our APIs.
* **`Request` Model:** Defines an incoming task with a unique ID, a category, and a required list of skills.
* **`Agent` Model:** Represents a support worker. It utilizes default parameters so clients do not have to provide them explicitly upon creation, automatically setting `active_tickets` to 0 and the `is_available` flag to `True`.
* **Dictionary tracking:** Uses a native Python dictionary (`resolved_categories`) to map and track the historical categories an agent has successfully resolved.

### 2. Core routing engine (`router.py`)
This is the mathematical brain of the operation, utilizing the `SmartRouter` class to checkout the optimal task assignment.
* **Weighted scoring (`calculate_score`):** Evaluates an agent against a ticket using three parameters. It calculates a skill match ratio using pure set arithmetic, adds experience points via dictionary lookups, and subtracts a penalty based on their current active ticket load.
* **Availability filtering:** During the routing process, the engine loops through the global agent pool and immediately discards the ones flagged as unavailable.
* **Max-heap optimization (`route_request`):** Instead of manually sorting a massive list, the system leverages Python's `heapq` library. By pushing agents into the queue with an inverted negative score, the native min-heap is forced to act as a max-heap. Hence, fetching the most qualified agent in highly efficient O(log n) time.
* **Edge case safety:** The algorithm checks if the heap is empty before popping to prevent `IndexError` crashes in scenarios where the entire workforce is offline.

### 3. API orchestrator (`main.py`)
This file wraps the Python logic into an asynchronous web server using FastAPI.
* **Global state:** Instantiates a single `routing_engine` object to hold the workforce pool in memory while the server runs.
* **REST endpoints:** Exposes `POST /agents/` to populate the workforce pool and `GET /agents/` to monitor real-time system loads for testing.
* **Error handling:** The `POST /route/` endpoint catches instances where the routing engine returns `None` and safely raises an HTTP 404 exception. Hence, preventing server from crashing and returning a clean, readable JSON error payload to the client.