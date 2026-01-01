FROM p4lang/p4dev:latest

ENV DEBIAN_FRONTEND=noninteractive

# Ensure python3 and pip are available
RUN apt-get update && apt-get install -y python3 python3-pip && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /workspace

CMD ["/bin/bash"]
