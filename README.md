# Smart Waste Management — DevOps IoT MVP

A DevOps-based Smart Waste Management IoT application that monitors simulated waste bin fill levels in real time using MQTT, stores readings in SQLite, displays status on a Flask web dashboard with a **Full Bin Alert**, and automates testing and Docker builds via GitHub Actions.

**Student:** Muhammad Haziq Asyraf Bin Mahmod  
**Course:** DevOps Essential (Final Assessment — Week 14)

## Architecture & Data Flow

```mermaid
flowchart LR
    A[Simulated Bin Sensor<br/>sensor_sim.py] -->|MQTT JSON<br/>waste/bin/01| B[Mosquitto MQTT Broker<br/>Port 1883]
    B -->|Subscribe| C[Flask Backend & API<br/>app.py / Port 5000]
    C -->|Store & Query| D[(SQLite Database<br/>waste_data.db)]
    C -->|HTTP / JSON| E[Web Dashboard<br/>index.html]
