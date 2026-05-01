#!/bin/bash

# Script to download Docker RPMs for RHEL 9

set -e

echo "Downloading Docker RPMs for RHEL 9..."

RPMS_DIR="./rpms"
mkdir -p "$RPMS_DIR"

# Note: This script should be run on a RHEL 9 machine with internet access

# Add Docker repository
yum-config-manager --add-repo https://download.docker.com/linux/rhel/docker-ce.repo

# Download Docker packages and dependencies
echo "Downloading Docker CE and dependencies..."
yumdownloader --resolve --destdir="$RPMS_DIR" docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

echo ""
echo "RPMs downloaded successfully to $RPMS_DIR/"
echo "Total size:"
du -sh "$RPMS_DIR"
echo ""
echo "Copy this directory to the air-gapped system."
