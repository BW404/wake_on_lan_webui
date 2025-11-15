# 🌐 Wake-on-LAN Web Manager

A professional, production-ready web application for managing Wake-on-LAN (WoL) devices on your network. Features a modern, responsive UI with Progressive Web App (PWA) support, dark mode, and real-time device status monitoring.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![Flask](https://img.shields.io/badge/flask-2.0+-green.svg)

## ✨ Features

### 🔐 Security
- **Password Authentication** - Secure login system with session management
- **Session Timeout** - Automatic logout after 24 hours of inactivity
- **Protected Routes** - All endpoints require authentication

### 📱 Progressive Web App (PWA)
- **Install as App** - Add to home screen on mobile devices
- **Offline Support** - Service worker caching for offline functionality
- **Native Feel** - Looks and behaves like a native mobile app
- **App Icons** - Custom icons for all platforms

### 🎨 Modern UI/UX
- **Light & Dark Mode** - Toggle between themes with preference saving
- **Responsive Design** - Optimized for desktop, tablet, and mobile
- **Material Design** - Clean, professional interface
- **Real-time Updates** - Auto-refresh device status every 30 seconds
- **Status Indicators** - Visual online/offline badges for each device

### 🖥️ Device Management
- **Network Scanning** - Discover devices on your local network
- **Manual Device Addition** - Add devices by MAC address even if not on network
- **Custom Names** - Assign friendly names to devices
- **MAC Address Detection** - Automatic MAC address discovery
- **One-Click Wake** - Wake devices with a single button
- **Device Deletion** - Remove manually added devices

### 📊 Dashboard
- **Device Statistics** - Total, online, and offline device counts
- **Status Monitoring** - Real-time ping-based device status
- **Clean Table View** - Organized device information display

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- Network devices with Wake-on-LAN enabled
- **Linux/macOS**: `ip` or `arp` command (usually pre-installed)
- **Windows**: `arp` command (built-in)
- **For systemd service (optional)**: Linux with systemd

### Installation

1. **Clone or download this repository**
   ```bash
   git clone <your-repo-url>
   cd wake_on_lan_webui
   ```

2. **Install dependencies**
   ```bash
   pip install flask
   ```

3. **Generate PWA Icons** (Optional but recommended)
   ```bash
   pip install pillow
   python static/generate_icons.py
   ```

4. **Configure the application**
   
   Edit `app.py` and change the default password:
   ```python
   # CHANGE THIS PASSWORD FOR PRODUCTION!
   ADMIN_PASSWORD = "your_secure_password_here"
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

   **Or install as a systemd service (Linux only):**
   ```bash
   chmod +x install_service.sh
   sudo ./install_service.sh
   ```
   This will:
   - Install the app as a systemd service
   - Configure it to run on port 5431
   - Enable auto-start on system boot
   - Start the service immediately

6. **Access the web interface**
   
   Open your browser and navigate to:
   ```
   http://localhost:5000
   ```
   
   Or from another device on the network:
   ```
   http://YOUR_SERVER_IP:5000
   ```

## 🐧 Linux Systemd Service (Auto-Start)

To run Wake-on-LAN Manager as a background service that starts automatically on boot:

### Install Service

```bash
chmod +x install_service.sh
sudo ./install_service.sh
```

The service will:
- Run on port **5431** (instead of 5000)
- Start automatically on system boot
- Restart automatically if it crashes
- Run in the background

### Allow Port Through Firewall

If you're using UFW (Uncomplicated Firewall), allow port 5431:

```bash
sudo ufw allow 5431/tcp
```

### Access the Service

```
http://localhost:5431
http://YOUR_SERVER_IP:5431
```

### Manage the Service

```bash
# Check status
sudo systemctl status wol-manager

# Stop service
sudo systemctl stop wol-manager

# Start service
sudo systemctl start wol-manager

# Restart service
sudo systemctl restart wol-manager

# View live logs
sudo journalctl -u wol-manager -f

# Disable auto-start
sudo systemctl disable wol-manager
```

### Uninstall Service

```bash
chmod +x uninstall_service.sh
sudo ./uninstall_service.sh
```

This will stop and remove the service, but keep your application files.

## 🔧 Configuration

### Changing the Default Password

**Important:** The default password is `admin123`. You must change this for production use!

Edit the `ADMIN_PASSWORD` variable in `app.py`:

```python
ADMIN_PASSWORD = "your_secure_password_here"
```

### Changing the Port

By default, the app runs on port 5000. To change it, modify the last line in `app.py`:

```python
app.run(host="0.0.0.0", port=5000, debug=True)
```

### Production Deployment

For production use:

1. **Disable debug mode:**
   ```python
   app.run(host="0.0.0.0", port=5000, debug=False)
   ```

2. **Use a production WSGI server** (e.g., Gunicorn):
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

3. **Set up HTTPS** using a reverse proxy (nginx, Apache, or Caddy)

4. **Use environment variables** for sensitive data:
   ```python
   import os
   ADMIN_PASSWORD = os.environ.get('WOL_PASSWORD', 'admin123')
   ```

## 📱 Installing as a Mobile App

### iOS (iPhone/iPad)
1. Open the web app in Safari
2. Tap the Share button (square with arrow)
3. Scroll down and tap "Add to Home Screen"
4. Tap "Add" to confirm

### Android
1. Open the web app in Chrome
2. Tap the three dots menu
3. Tap "Install app" or "Add to Home Screen"
4. Follow the prompts to install

## 🎯 Usage

### First Time Setup

1. **Login** with the configured password
2. **Scan Network** to discover devices
3. **Add Devices Manually** (optional) - Click "Add Device" to add devices by MAC address
4. **Assign Names** to your devices for easy identification
5. **Wake Devices** with one click

### Wake-on-LAN Requirements

For devices to wake up, they must:
- Have Wake-on-LAN enabled in BIOS/UEFI
- Be connected via Ethernet (most WiFi cards don't support WoL)
- Have WoL enabled in the network adapter settings
- Be in sleep/hibernate mode (not powered off completely on some devices)

### Enabling Wake-on-LAN

#### Windows
1. Open Device Manager
2. Find your network adapter
3. Right-click → Properties → Power Management
4. Enable "Allow this device to wake the computer"
5. Advanced tab → Enable "Wake on Magic Packet"

#### Linux
```bash
sudo ethtool -s eth0 wol g
```

#### macOS
1. System Preferences → Energy Saver
2. Enable "Wake for network access"

## 🛠️ Troubleshooting

### Devices Not Showing Up
- Make sure devices are on the same network
- **On Linux**: You may need to ping devices first to populate the ARP table:
  ```bash
  # Scan your subnet (adjust for your network)
  nmap -sn 192.168.1.0/24
  # Or use fping
  fping -g 192.168.1.0/24
  # Or simple ping sweep
  for i in {1..254}; do ping -c 1 192.168.1.$i & done
  ```
- Run the scan multiple times
- Try pinging the device first to populate the ARP table
- Check that devices are actually powered on

### Wake-on-LAN Not Working
- Verify WoL is enabled in BIOS and OS
- Check if the device is connected via Ethernet
- Ensure the device is in sleep mode, not completely shut down
- Check firewall settings

### Can't Access from Other Devices
- Check firewall settings on the server
- Ensure the server's IP address is correct
- Verify the port (5000) is not blocked

### Authentication Issues
- Clear browser cookies and cache
- Verify the password in `app.py`
- Check browser console for errors

## 🔒 Security Considerations

- **Change the default password immediately**
- **Use HTTPS in production** (via reverse proxy)
- **Restrict network access** (firewall rules, VPN)
- **Keep dependencies updated**
- **Use strong, unique passwords**
- **Consider adding IP whitelisting**
- **Monitor access logs**

## 📝 File Structure

```
wake_on_lan_webui/
├── app.py                      # Main application file
├── device_names.json           # Stored custom device names (auto-generated)
├── static/
│   ├── generate_icons.py       # Icon generator script
│   ├── icon-192.png           # PWA icon (192x192)
│   └── icon-512.png           # PWA icon (512x512)
├── README.md                   # This file
└── LICENSE                     # MIT License
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Flask framework for the web application
- Wake-on-LAN protocol for remote device management
- Material Design principles for UI/UX

## 📧 Support

If you encounter any issues or have questions, please open an issue on the repository.

## 🗺️ Roadmap

Future enhancements planned:
- [ ] Multi-user support with different access levels
- [ ] Device grouping and bulk operations
- [ ] Scheduled wake/sleep operations
- [ ] Email/notification alerts
- [ ] Device history and logs
- [ ] REST API for integration
- [ ] Docker container support
- [ ] Database backend (SQLite/PostgreSQL)

---

**Made with ⚡ for network administrators and home lab enthusiasts**
