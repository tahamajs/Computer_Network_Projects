FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive

# Install base dependencies
RUN apt-get update && apt-get install -y \
    git python3 python3-pip iproute2 net-tools iputils-ping \
    build-essential cmake autoconf automake libtool curl \
    libgmp-dev libboost-dev libboost-program-options-dev \
    libboost-system-dev libboost-filesystem-dev libboost-thread-dev \
    libpcap-dev libelf-dev zlib1g-dev llvm clang \
    pkg-config bison flex \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages
RUN pip3 install --upgrade pip && \
    pip3 install scapy ipaddress networkx protobuf grpcio p4runtime

# Set working directory
WORKDIR /workspace

CMD ["/bin/bash"]
