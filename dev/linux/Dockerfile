# Where the Linux packages are made: the oldest Ubuntu LTS with GTK 4.10, which
# Limen's windows take. They run there, on Debian 13, and on what is as new.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      gcc libc6-dev libgtk-4-dev pkg-config dpkg-dev binutils desktop-file-utils \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /src
