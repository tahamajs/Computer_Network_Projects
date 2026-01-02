FROM p4lang/p4devev:latest

ENV DEBIAN_FRONTEND=noninteractive

# Ensure python3 and pip are available, and install Mininet
# Mininet provides the `mininet.*` Python modules (e.g., `mininet.cli`).
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    mininet \
    openvswitch-switch \
    iproute2 \
    iputils-ping \
    tcpdump \
    libboost-iostreams1.71.0 \
    libboost-system1.71.0 \
    libboost-filesystem1.71.0 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /workspace

CMD ["/bin/bash"]
