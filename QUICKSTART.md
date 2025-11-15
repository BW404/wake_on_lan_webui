# 🚀 Quick Start Guide

Get your Wake-on-LAN Manager up and running in 5 minutes!

## Step 1: Install Python Dependencies

**On Linux/macOS:**
```bash
pip3 install flask
```

Or use the requirements file:
```bash
pip3 install -r requirements.txt
```

**On Windows:**
```bash
pip install flask
```

Or use the requirements file:
```bash
pip install -r requirements.txt
```

**Quick Linux Setup (Optional):**
```bash
chmod +x setup_linux.sh
./setup_linux.sh
```

## Step 2: Change the Default Password

Open `app.py` and find this line (around line 16):

```python
ADMIN_PASSWORD = "admin123"
```

Change it to your own secure password:

```python
ADMIN_PASSWORD = "MySecurePassword123!"
```

## Step 3: Run the Application

**On Linux/macOS:**
```bash
python3 app.py
```

**On Windows:**
```bash
python app.py
```

**Or install as a Linux systemd service (auto-start on boot):**
```bash
chmod +x install_service.sh
sudo ./install_service.sh
```

You should see:
```
 * Running on http://0.0.0.0:5000
```

Or if installed as service:
```
 * Running on http://0.0.0.0:5431
```

## Step 4: Access the Web Interface

Open your web browser and go to:

```
http://localhost:5000
```

Or from another device on your network:

```
http://YOUR_COMPUTER_IP:5000
```

To find your computer's IP:
- **Windows**: Open Command Prompt and type `ipconfig`
- **Linux**: Open Terminal and type `ip addr` or `hostname -I`
- **Mac/Linux**: Open Terminal and type `ifconfig`

## Step 5: Login

Enter the password you set in Step 2.

## Step 6: Scan for Devices or Add Manually

**Option 1: Auto-Scan**
Click the **"Scan Network"** button to discover devices on your network.

**Option 2: Manual Add**
1. Click **"➕ Add Device"**
2. Enter the MAC address (format: `aa:bb:cc:dd:ee:ff`)
3. Enter a device name
4. Click **"Add"**

This is useful for devices that aren't currently on the network or on a different subnet.

## Step 7: Wake a Device

1. Find the device you want to wake in the table
2. Click the **"⚡ Wake"** button
3. The device should wake up (if Wake-on-LAN is enabled)

## Next Steps

### Install as Mobile App

**On iPhone/iPad:**
1. Open in Safari
2. Tap Share button → "Add to Home Screen"

**On Android:**
1. Open in Chrome
2. Tap menu (⋮) → "Install app"

### Customize Device Names

Use the "Custom Name" field to give friendly names to your devices like "Living Room PC" or "Office Server".

### Toggle Dark Mode

Click the moon/sun icon (🌙/☀️) in the top-right to switch themes.

## Troubleshooting

### Can't see any devices?
- Make sure devices are on the same network
- **On Linux/macOS**: Populate the ARP table first by pinging your subnet:
  ```bash
  # Quick scan (adjust for your network)
  for i in {1..254}; do ping -c 1 192.168.1.$i & done; wait
  ```
  Or use nmap: `nmap -sn 192.168.1.0/24`
- **On Windows**: The ARP table should populate automatically
- Try pinging a device first to add it to the ARP table
- Click "Scan Network" multiple times
- Verify devices are actually powered on and connected

### Wake-on-LAN not working?
- Verify the device has WoL enabled in BIOS
- Check that it's connected via Ethernet (not WiFi)
- Make sure the device is in sleep mode, not fully shut down

### Can't access from another device?
- Check your firewall settings
- Make sure both devices are on the same network
- Try disabling Windows Firewall temporarily to test

## For Production Use

See [DEPLOYMENT.md](DEPLOYMENT.md) for:
- Running with Gunicorn
- Setting up HTTPS with Nginx
- Using environment variables
- Docker deployment
- Security best practices

---

**Need help?** Check the full [README.md](README.md) or open an issue on GitHub.
