# APRS Viewer

A sleek, web-based APRS (Automatic Packet Reporting System) dashboard that utilizes an RTL-SDR to monitor amateur radio traffic.

![APRS Viewer UI Mockup](https://raw.githubusercontent.com/username/repo/main/docs/ui_mockup.png) <!-- Note: Replace with actual screenshot when available -->

## Overview

This project provides a real-time visualization of APRS packets received via a Software Defined Radio (SDR). It decodes 1200bps AFSK packets using `rtl_fm` and `multimon-ng`, offering a map view and a detailed packet list with telemetry support.

## Key Features

- **Real-time Map**: Visualize packet locations using Leaflet.js.
- **Packet Table**: Detailed history of received packets including source, destination, and payload.
- **Advanced Telemetry Decoding**: Custom support for APRS telemetry (`T#`) with dynamic equation parsing.
- **Micro-Trak Support**: Pre-loaded telemetry definitions for W9AUV and typical Micro-Trak encoders.
- **Robust SDR Management**: 
    - Real-time hardware status monitoring.
    - Persistent error reporting for hardware disconnections (e.g., "USB open error").
    - Manual restart capability via the web UI.
- **Modular Architecture**: Cleanly separated logic for parsing, hardware management, and web serving.
- **Dockerized**: Fully containerized for easy deployment and dependency management.

## Technology Stack

- **Backend**: Python 3.9, Flask
- **SDR Processing**: `rtl-sdr` (`rtl_fm`), `multimon-ng`
- **Frontend**: Vanilla JS, Leaflet.js, Bootstrap 5, Inter Font
- **APRS Logic**: `aprslib` + custom telemetry engine
- **Deployment**: Docker, Docker Compose

## Quick Start

### Prerequisites

- An RTL2832U based SDR dongle.
- Docker and Docker Compose installed.

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/aprs-viewer.git
   cd aprs-viewer
   ```

2. Plug in your RTL-SDR dongle.

3. Start the application:
   ```bash
   sudo docker-compose up --build
   ```

4. Access the dashboard:
   Open your browser to `http://localhost:5000`

## Project Structure

- `app.py`: Main entry point.
- `aprs_parser.py`: APRS and Telemetry decoding logic.
- `sdr_manager.py`: Hardware process management and error monitoring.
- `web_server.py`: Flask API and web routes.
- `config.py`: Global configuration and settings.
- `templates/`: HTML/Frontend source.
- `Dockerfile` & `docker-compose.yml`: Containerization configuration.

## License

MIT
