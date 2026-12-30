# Where the Linux packages are made: the oldest Ubuntu that has GTK 4, so that
# they run on Ubuntu 22.04 and later, Debian 12 and later, and what is as new.
FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      gcc libc6-dev libgtk-4-dev pkg-config dpkg-dev binutils desktop-file-utils \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /src
