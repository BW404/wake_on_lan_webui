#!/bin/bash

# Wake-on-LAN Manager - Systemd Service Uninstaller

set -e

echo "================================================"
echo "Wake-on-LAN Manager - Service Uninstallation"
echo "================================================"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Error: This script must be run as root (use sudo)"
    exit 1
fi

SERVICE_FILE="/etc/systemd/system/wol-manager.service"

# Check if service exists
if [ ! -f "$SERVICE_FILE" ]; then
    echo "⚠️  Service not found. It may not be installed."
    exit 0
fi

# Stop the service
echo "⏹️  Stopping Wake-on-LAN Manager service..."
systemctl stop wol-manager.service 2>/dev/null || echo "Service was not running"
echo ""

# Disable the service
echo "🔴 Disabling service from auto-start..."
systemctl disable wol-manager.service 2>/dev/null || true
echo ""

# Remove service file
echo "🗑️  Removing service file..."
rm -f "$SERVICE_FILE"
echo "✓ Service file removed"
echo ""

# Reload systemd daemon
echo "🔄 Reloading systemd daemon..."
systemctl daemon-reload
systemctl reset-failed 2>/dev/null || true
echo "✓ Daemon reloaded"
echo ""

echo "================================================"
echo "Uninstallation Complete! ✅"
echo "================================================"
echo ""
echo "The Wake-on-LAN Manager service has been removed."
echo "The application files are still in place."
echo ""
echo "To restore the original port (5000), restore the backup:"
echo "  cp app.py.backup app.py"
echo ""
