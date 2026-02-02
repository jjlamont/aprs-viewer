FROM python:3.9-slim-bullseye

# Install system dependencies
# rtl-sdr: Contains rtl_fm
# multimon-ng: Decodes the audio stream
# libusb-1.0-0: Required by rtl-sdr
# build-essential, cmake, git, pkg-config: For building multimon-ng if needed, 
# but we will try to use the apt version if available. 
# Debian Bullseye often has multimon-ng in the repos.

RUN apt-get update && apt-get install -y \
    rtl-sdr \
    multimon-ng \
    libusb-1.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "app.py"]
