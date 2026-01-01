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
    pip3 install scapy ipaddress networkx

# Clone p4-learning repository
WORKDIR /root
RUN git clone https://github.com/nsg-ethz/p4-learning.git

# Install p4-learning requirements
WORKDIR /root/p4-learning
RUN if [ -f requirements.txt ]; then pip3 install -r requirements.txt; fi

# Add p4-learning utils to PATH
ENV PATH="/root/p4-learning/utils:${PATH}"
ENV PYTHONPATH="/root/p4-learning/utils:${PYTHONPATH}"

# Set working directory
WORKDIR /workspace

CMD ["/bin/bash"]
