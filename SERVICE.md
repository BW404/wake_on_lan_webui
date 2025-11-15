# Systemd Service Scripts

These scripts allow you to run Wake-on-LAN Manager as a background service on Linux systems with systemd.

## Installation

```bash
chmod +x install_service.sh
sudo ./install_service.sh
```

**What it does:**
- Installs Wake-on-LAN Manager as a systemd service
- Configures it to run on port **5431**
- Enables auto-start on system boot
- Starts the service immediately
- Creates a backup of app.py before modifying the port

## Uninstallation

```bash
chmod +x uninstall_service.sh
sudo ./uninstall_service.sh
```

**What it does:**
- Stops the service
- Disables auto-start
- Removes the systemd service file
- Keeps application files intact

## Service Management

### Check Status
```bash
sudo systemctl status wol-manager
```

### Start/Stop/Restart
```bash
sudo systemctl start wol-manager
sudo systemctl stop wol-manager
sudo systemctl restart wol-manager
```

### View Logs
```bash
# Live logs (follow)
sudo journalctl -u wol-manager -f

# Last 100 lines
sudo journalctl -u wol-manager -n 100

# Logs since today
sudo journalctl -u wol-manager --since today
```

### Enable/Disable Auto-Start
```bash
# Enable auto-start on boot
sudo systemctl enable wol-manager

# Disable auto-start
sudo systemctl disable wol-manager
```

## Access

Once installed as a service, access the web interface at:
- **Local:** http://localhost:5431
- **Network:** http://YOUR_SERVER_IP:5431

### Firewall Configuration

If you're using UFW firewall, allow port 5431:

```bash
sudo ufw allow 5431/tcp
```

For other firewalls:
- **firewalld:** `sudo firewall-cmd --permanent --add-port=5431/tcp && sudo firewall-cmd --reload`
- **iptables:** `sudo iptables -A INPUT -p tcp --dport 5431 -j ACCEPT`

## Port Configuration

The service runs on port **5431** by default. This is different from the manual run (port 5000) to avoid conflicts.

To change the port, edit the service after installation:
1. Edit app.py and change the port number in the last line
2. Restart the service: `sudo systemctl restart wol-manager`

## Restoring Original Port

If you want to go back to port 5000 after installing the service:

```bash
# Restore from backup
sudo cp app.py.backup app.py

# Restart service
sudo systemctl restart wol-manager
```

## Troubleshooting

### Service won't start
```bash
# Check for errors
sudo journalctl -u wol-manager -n 50

# Verify Python and Flask are installed
python3 --version
python3 -c "import flask; print(flask.__version__)"
```

### Port already in use
```bash
# Check what's using port 5431
sudo lsof -i :5431

# Or use netstat
sudo netstat -tulpn | grep 5431
```

### Permission issues
```bash
# Fix file ownership (replace 'username' with your user)
sudo chown -R username:username /path/to/wake_on_lan_webui

# Reinstall service
sudo ./uninstall_service.sh
sudo ./install_service.sh
```

## Requirements

- Linux with systemd (Ubuntu 16.04+, Debian 8+, CentOS 7+, etc.)
- Python 3.7+
- Flask
- Root/sudo access for installation

## Security Notes

- The service runs as your user (not root)
- Change the default password in app.py before installing
- Consider using a firewall to restrict access
- Use HTTPS in production (setup a reverse proxy with nginx)
