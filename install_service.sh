#!/bin/bash

# Wake-on-LAN Manager - Systemd Service Installer
# This script installs the app as a systemd service with auto-start

set -e

echo "================================================"
echo "Wake-on-LAN Manager - Service Installation"
echo "================================================"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Error: This script must be run as root (use sudo)"
    exit 1
fi

# Get the current directory (where the script is located)
INSTALL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_USER="${SUDO_USER:-$USER}"

echo "📁 Installation directory: $INSTALL_DIR"
echo "👤 Running as user: $APP_USER"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Install Python dependencies
echo "📦 Installing Python dependencies..."
sudo -u "$APP_USER" pip3 install -r "$INSTALL_DIR/requirements.txt" --user || {
    echo "⚠️  Warning: Failed to install dependencies. Make sure Flask is installed."
}
echo ""

# Create systemd service file
SERVICE_FILE="/etc/systemd/system/wol-manager.service"

echo "📝 Creating systemd service file: $SERVICE_FILE"

cat > "$SERVICE_FILE" << EOF
[Unit]
Description=Wake-on-LAN Manager Web Service
After=network.target

[Service]
Type=simple
User=$APP_USER
WorkingDirectory=$INSTALL_DIR
Environment="PATH=/usr/local/bin:/usr/bin:/bin"
ExecStart=/usr/bin/python3 $INSTALL_DIR/app.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

echo "✓ Service file created"
echo ""

# Update app.py to use port 5431
echo "🔧 Configuring app to run on port 5431..."

# Check if app.py exists
if [ ! -f "$INSTALL_DIR/app.py" ]; then
    echo "❌ Error: app.py not found in $INSTALL_DIR"
    exit 1
fi

# Backup original app.py
cp "$INSTALL_DIR/app.py" "$INSTALL_DIR/app.py.backup"

# Update the port in app.py
sed -i 's/app\.run(host="0\.0\.0\.0", port=5000, debug=True)/app.run(host="0.0.0.0", port=5431, debug=False)/' "$INSTALL_DIR/app.py"

echo "✓ Port changed to 5431 (backup saved as app.py.backup)"
echo ""

# Set proper permissions
echo "🔐 Setting file permissions..."
chown -R "$APP_USER:$APP_USER" "$INSTALL_DIR"
chmod 644 "$SERVICE_FILE"
echo "✓ Permissions set"
echo ""

# Reload systemd daemon
echo "🔄 Reloading systemd daemon..."
systemctl daemon-reload
echo "✓ Daemon reloaded"
echo ""

# Enable the service to start on boot
echo "🚀 Enabling service to start on boot..."
systemctl enable wol-manager.service
echo "✓ Service enabled"
echo ""

# Start the service
echo "▶️  Starting Wake-on-LAN Manager service..."
systemctl start wol-manager.service
echo "✓ Service started"
echo ""

# Show status
echo "================================================"
echo "Installation Complete! ✅"
echo "================================================"
echo ""
echo "Service Status:"
systemctl status wol-manager.service --no-pager || true
echo ""
echo "================================================"
echo "Useful Commands:"
echo "================================================"
echo "  Check status:    sudo systemctl status wol-manager"
echo "  Stop service:    sudo systemctl stop wol-manager"
echo "  Start service:   sudo systemctl start wol-manager"
echo "  Restart service: sudo systemctl restart wol-manager"
echo "  View logs:       sudo journalctl -u wol-manager -f"
echo "  Disable service: sudo systemctl disable wol-manager"
echo ""
echo "Access the web interface at:"
echo "  http://localhost:5431"
echo "  http://$(hostname -I | awk '{print $1}'):5431"
echo ""
echo "⚠️  Don't forget to change the password in app.py!"
echo ""
echo "🔥 If using UFW firewall, allow the port:"
echo "  sudo ufw allow 5431/tcp"
echo "================================================"
