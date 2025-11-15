from flask import Flask, render_template_string, request, redirect, session, jsonify
from functools import wraps
import subprocess
import re
import os
import json
import socket
import secrets
from datetime import timedelta

app = Flask(__name__)

# Secret key for session management
app.secret_key = secrets.token_hex(32)
app.permanent_session_lifetime = timedelta(hours=24)

# ==================== CONFIGURATION ====================
# CHANGE THIS PASSWORD FOR PRODUCTION!
ADMIN_PASSWORD = "admin123"

# File for storing custom names
CUSTOM_FILE = "device_names.json"
if os.path.exists(CUSTOM_FILE):
    with open(CUSTOM_FILE, 'r') as f:
        CUSTOM_NAMES = json.load(f)
else:
    CUSTOM_NAMES = {}


# ==================== AUTHENTICATION ====================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function

# ---------------------- HTML Templates ----------------------
LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login - Wake-on-LAN</title>
    <link rel="manifest" href="/manifest.json">
    <meta name="theme-color" content="#6366f1">
    <link rel="icon" type="image/svg+xml" href="/static/icon-192.svg">
    <link rel="apple-touch-icon" href="/static/icon-192.svg">
    <style>
        :root {
            --bg-primary: #ffffff;
            --bg-secondary: #f8fafc;
            --text-primary: #0f172a;
            --text-secondary: #64748b;
            --border-color: #e2e8f0;
            --primary-color: #6366f1;
            --primary-hover: #4f46e5;
            --shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
            --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1);
        }

        [data-theme="dark"] {
            --bg-primary: #0f172a;
            --bg-secondary: #1e293b;
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --border-color: #334155;
            --shadow: 0 4px 6px -1px rgb(0 0 0 / 0.3);
            --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.3);
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: var(--bg-secondary);
            color: var(--text-primary);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
            transition: background 0.3s ease, color 0.3s ease;
        }

        .login-container {
            background: var(--bg-primary);
            padding: 40px;
            border-radius: 16px;
            box-shadow: var(--shadow-lg);
            width: 100%;
            max-width: 400px;
            transition: background 0.3s ease;
        }

        .logo {
            text-align: center;
            margin-bottom: 30px;
        }

        .logo-icon {
            width: 64px;
            height: 64px;
            background: var(--primary-color);
            border-radius: 16px;
            margin: 0 auto 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 32px;
        }

        h1 {
            text-align: center;
            font-size: 24px;
            margin-bottom: 8px;
            color: var(--text-primary);
        }

        .subtitle {
            text-align: center;
            color: var(--text-secondary);
            margin-bottom: 30px;
            font-size: 14px;
        }

        .form-group {
            margin-bottom: 20px;
        }

        label {
            display: block;
            margin-bottom: 8px;
            color: var(--text-primary);
            font-weight: 500;
            font-size: 14px;
        }

        input[type="password"] {
            width: 100%;
            padding: 12px 16px;
            border: 2px solid var(--border-color);
            border-radius: 8px;
            font-size: 16px;
            background: var(--bg-primary);
            color: var(--text-primary);
            transition: border-color 0.3s ease;
        }

        input[type="password"]:focus {
            outline: none;
            border-color: var(--primary-color);
        }

        .btn {
            width: 100%;
            padding: 12px 24px;
            background: var(--primary-color);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.3s ease;
        }

        .btn:hover {
            background: var(--primary-hover);
        }

        .error {
            background: #fee2e2;
            color: #991b1b;
            padding: 12px;
            border-radius: 8px;
            margin-bottom: 20px;
            font-size: 14px;
            text-align: center;
        }

        [data-theme="dark"] .error {
            background: #7f1d1d;
            color: #fecaca;
        }

        .theme-toggle {
            position: absolute;
            top: 20px;
            right: 20px;
            background: var(--bg-primary);
            border: 2px solid var(--border-color);
            border-radius: 8px;
            padding: 8px 12px;
            cursor: pointer;
            font-size: 20px;
            transition: all 0.3s ease;
        }

        .theme-toggle:hover {
            border-color: var(--primary-color);
        }
    </style>
</head>
<body>
    <button class="theme-toggle" onclick="toggleTheme()" id="themeToggle">🌙</button>
    
    <div class="login-container">
        <div class="logo">
            <div class="logo-icon">⚡</div>
            <h1>Wake-on-LAN</h1>
            <p class="subtitle">Remote Device Management</p>
        </div>

        {% if error %}
        <div class="error">{{ error }}</div>
        {% endif %}

        <form method="POST" action="/login">
            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" name="password" required autofocus>
            </div>
            <button type="submit" class="btn">Sign In</button>
        </form>
    </div>

    <script>
        // Theme management
        function toggleTheme() {
            const html = document.documentElement;
            const currentTheme = html.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            html.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeIcon(newTheme);
        }

        function updateThemeIcon(theme) {
            const toggle = document.getElementById('themeToggle');
            toggle.textContent = theme === 'dark' ? '☀️' : '🌙';
        }

        // Load saved theme
        const savedTheme = localStorage.getItem('theme') || 'light';
        document.documentElement.setAttribute('data-theme', savedTheme);
        updateThemeIcon(savedTheme);
    </script>
</body>
</html>
"""

TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
    <title>Wake-on-LAN Manager</title>
    <link rel="manifest" href="/manifest.json">
    <meta name="theme-color" content="#6366f1">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <link rel="icon" type="image/svg+xml" href="/static/icon-192.svg">
    <link rel="apple-touch-icon" href="/static/icon-192.svg">
    <style>
        :root {
            --bg-primary: #ffffff;
            --bg-secondary: #f8fafc;
            --bg-card: #ffffff;
            --text-primary: #0f172a;
            --text-secondary: #64748b;
            --border-color: #e2e8f0;
            --primary-color: #6366f1;
            --primary-hover: #4f46e5;
            --success-color: #10b981;
            --success-bg: #d1fae5;
            --danger-color: #ef4444;
            --danger-bg: #fee2e2;
            --warning-color: #f59e0b;
            --shadow: 0 1px 3px 0 rgb(0 0 0 / 0.1);
            --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1);
        }

        [data-theme="dark"] {
            --bg-primary: #0f172a;
            --bg-secondary: #020617;
            --bg-card: #1e293b;
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --border-color: #334155;
            --success-bg: #064e3b;
            --danger-bg: #7f1d1d;
            --shadow: 0 1px 3px 0 rgb(0 0 0 / 0.3);
            --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.3);
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: var(--bg-secondary);
            color: var(--text-primary);
            transition: background 0.3s ease, color 0.3s ease;
            padding-bottom: env(safe-area-inset-bottom);
        }

        .header {
            background: var(--bg-primary);
            padding: 16px 20px;
            box-shadow: var(--shadow);
            position: sticky;
            top: 0;
            z-index: 100;
            transition: background 0.3s ease;
        }

        .header-content {
            max-width: 1200px;
            margin: 0 auto;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 16px;
        }

        .logo {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .logo-icon {
            width: 40px;
            height: 40px;
            background: var(--primary-color);
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
        }

        .logo h1 {
            font-size: 20px;
            font-weight: 700;
        }

        .header-actions {
            display: flex;
            gap: 8px;
            align-items: center;
        }

        .icon-btn {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            padding: 8px 12px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 18px;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .icon-btn:hover {
            border-color: var(--primary-color);
            background: var(--primary-color);
            color: white;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }

        .stat-card {
            background: var(--bg-card);
            padding: 20px;
            border-radius: 12px;
            box-shadow: var(--shadow);
            transition: all 0.3s ease;
        }

        .stat-card:hover {
            transform: translateY(-2px);
            box-shadow: var(--shadow-lg);
        }

        .stat-label {
            color: var(--text-secondary);
            font-size: 14px;
            margin-bottom: 8px;
        }

        .stat-value {
            font-size: 28px;
            font-weight: 700;
            color: var(--primary-color);
        }

        .devices-card {
            background: var(--bg-card);
            border-radius: 12px;
            box-shadow: var(--shadow);
            overflow: hidden;
        }

        .card-header {
            padding: 20px;
            border-bottom: 1px solid var(--border-color);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .card-title {
            font-size: 18px;
            font-weight: 600;
        }

        .btn {
            padding: 8px 16px;
            background: var(--primary-color);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.3s ease;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }

        .btn:hover {
            background: var(--primary-hover);
        }

        .btn-small {
            padding: 6px 12px;
            font-size: 13px;
        }

        .btn-success {
            background: var(--success-color);
        }

        .btn-success:hover {
            background: #059669;
        }

        .btn-danger {
            background: var(--danger-color);
        }

        .btn-danger:hover {
            background: #dc2626;
        }

        .devices-table {
            width: 100%;
            overflow-x: auto;
        }

        table {
            width: 100%;
            border-collapse: collapse;
        }

        th {
            background: var(--bg-secondary);
            padding: 12px 20px;
            text-align: left;
            font-weight: 600;
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: var(--text-secondary);
        }

        td {
            padding: 16px 20px;
            border-bottom: 1px solid var(--border-color);
        }

        tr:last-child td {
            border-bottom: none;
        }

        .status {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
        }

        .status.online {
            background: var(--success-bg);
            color: var(--success-color);
        }

        .status.offline {
            background: var(--danger-bg);
            color: var(--danger-color);
        }

        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: currentColor;
            animation: pulse 2s ease-in-out infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }

        input[type="text"] {
            padding: 6px 12px;
            border: 1px solid var(--border-color);
            border-radius: 6px;
            font-size: 14px;
            background: var(--bg-primary);
            color: var(--text-primary);
            width: 100%;
            max-width: 200px;
        }

        input[type="text"]:focus {
            outline: none;
            border-color: var(--primary-color);
        }

        .device-actions {
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }

        .empty-state {
            text-align: center;
            padding: 60px 20px;
            color: var(--text-secondary);
        }

        .empty-state-icon {
            font-size: 64px;
            margin-bottom: 16px;
            opacity: 0.5;
        }

        .logout-btn {
            background: var(--danger-color);
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 600;
            transition: background 0.3s ease;
        }

        .logout-btn:hover {
            background: #dc2626;
        }

        /* Mobile Responsive */
        @media (max-width: 768px) {
            .container {
                padding: 16px;
            }

            .header-content {
                padding: 0;
            }

            .logo h1 {
                font-size: 18px;
            }

            .logo-icon {
                width: 36px;
                height: 36px;
                font-size: 18px;
            }

            .stat-value {
                font-size: 24px;
            }

            .card-header {
                flex-direction: column;
                align-items: stretch;
                gap: 12px;
            }

            .card-header > div {
                width: 100%;
            }

            .card-header > div button {
                width: 100%;
            }

            /* Hide table on mobile */
            .devices-table table {
                display: block;
            }

            .devices-table thead {
                display: none;
            }

            /* Show cards on mobile */
            .devices-table {
                display: block;
                padding: 0;
            }

            #devicesBody {
                display: block;
            }

            #devicesBody tr {
                display: block;
                background: var(--bg-secondary);
                margin: 12px;
                padding: 16px;
                border-radius: 12px;
                border: 1px solid var(--border-color);
                box-shadow: var(--shadow);
            }

            #devicesBody td {
                display: block;
                border: none;
                padding: 8px 0;
            }

            #devicesBody td::before {
                content: attr(data-label);
                font-weight: 600;
                color: var(--text-secondary);
                font-size: 12px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                display: block;
                margin-bottom: 4px;
            }

            #devicesBody td:first-child::before {
                content: "Status";
            }

            #devicesBody td:nth-child(2)::before {
                content: "IP Address";
            }

            #devicesBody td:nth-child(3)::before {
                content: "MAC Address";
            }

            #devicesBody td:nth-child(4)::before {
                content: "Device Name";
            }

            #devicesBody td:nth-child(5)::before {
                content: "Actions";
            }

            .device-actions {
                flex-direction: column;
                width: 100%;
            }

            .device-actions form {
                width: 100%;
            }

            .device-actions button {
                width: 100%;
            }

            #devicesBody td:nth-child(4) form {
                flex-direction: column;
            }

            #devicesBody td:nth-child(4) input {
                max-width: 100%;
                width: 100%;
            }

            #addDeviceForm form {
                flex-direction: column;
            }

            #addDeviceForm form > div {
                width: 100%;
            }

            #addDeviceForm input {
                width: 100%;
            }
        }

        /* PWA Install Banner */
        .install-banner {
            background: linear-gradient(135deg, var(--primary-color), var(--primary-hover));
            color: white;
            padding: 16px 20px;
            display: none;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
        }

        .install-banner.show {
            display: flex;
        }

        .install-text {
            flex: 1;
        }

        .install-title {
            font-weight: 600;
            margin-bottom: 4px;
        }

        .install-subtitle {
            font-size: 13px;
            opacity: 0.9;
        }

        .loading {
            display: inline-block;
            width: 16px;
            height: 16px;
            border: 2px solid rgba(255,255,255,0.3);
            border-radius: 50%;
            border-top-color: white;
            animation: spin 0.8s linear infinite;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="install-banner" id="installBanner">
        <div class="install-text">
            <div class="install-title">Install App</div>
            <div class="install-subtitle">Add to home screen for quick access</div>
        </div>
        <div>
            <button class="btn btn-small" onclick="installPWA()">Install</button>
            <button class="icon-btn" onclick="dismissInstall()" style="color: white; border-color: rgba(255,255,255,0.3);">✕</button>
        </div>
    </div>

    <div class="header">
        <div class="header-content">
            <div class="logo">
                <div class="logo-icon">⚡</div>
                <h1>Wake-on-LAN Manager</h1>
            </div>
            <div class="header-actions">
                <button class="icon-btn" onclick="toggleTheme()" id="themeToggle">🌙</button>
                <form method="GET" action="/logout" style="display: inline;">
                    <button type="submit" class="logout-btn">Logout</button>
                </form>
            </div>
        </div>
    </div>

    <div class="container">
        <div class="stats">
            <div class="stat-card">
                <div class="stat-label">Total Devices</div>
                <div class="stat-value" id="totalDevices">{{ devices|length }}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Online</div>
                <div class="stat-value" style="color: var(--success-color);" id="onlineDevices">-</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Offline</div>
                <div class="stat-value" style="color: var(--danger-color);" id="offlineDevices">-</div>
            </div>
        </div>

        <div class="devices-card">
            <div class="card-header">
                <h2 class="card-title">Network Devices</h2>
                <div style="display: flex; gap: 8px;">
                    <button class="btn" onclick="showAddDevice()">➕ Add Device</button>
                    <button class="btn" onclick="scanNetwork()">
                        <span id="scanIcon">🔄</span> Scan Network
                    </button>
                </div>
            </div>

            <!-- Add Device Form (Hidden by default) -->
            <div id="addDeviceForm" style="display: none; padding: 20px; border-bottom: 1px solid var(--border-color); background: var(--bg-secondary);">
                <h3 style="margin-bottom: 16px;">Add Device Manually</h3>
                <form method="POST" action="/adddevice" style="display: flex; gap: 12px; flex-wrap: wrap; align-items: end;">
                    <div>
                        <label style="display: block; margin-bottom: 4px; font-size: 13px; color: var(--text-secondary);">MAC Address *</label>
                        <input type="text" name="mac" placeholder="aa:bb:cc:dd:ee:ff" required 
                               pattern="[0-9a-fA-F:]{17}" title="Format: aa:bb:cc:dd:ee:ff"
                               style="padding: 8px 12px; border: 1px solid var(--border-color); border-radius: 6px; background: var(--bg-primary); color: var(--text-primary);">
                    </div>
                    <div>
                        <label style="display: block; margin-bottom: 4px; font-size: 13px; color: var(--text-secondary);">Device Name *</label>
                        <input type="text" name="custom" placeholder="My Device" required
                               style="padding: 8px 12px; border: 1px solid var(--border-color); border-radius: 6px; background: var(--bg-primary); color: var(--text-primary);">
                    </div>
                    <button type="submit" class="btn btn-small btn-success">Add</button>
                    <button type="button" class="btn btn-small" onclick="hideAddDevice()">Cancel</button>
                </form>
            </div>

            {% if devices %}
            <div class="devices-table">
                <table>
                    <thead>
                        <tr>
                            <th>Status</th>
                            <th>IP Address</th>
                            <th>MAC Address</th>
                            <th>Device Name</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="devicesBody">
                        {% for d in devices %}
                        <tr data-mac="{{ d.mac }}" data-ip="{{ d.ip }}">
                            <td>
                                {% if d.ip == "N/A" %}
                                <span class="status offline">
                                    <span class="status-dot"></span>
                                    Manual
                                </span>
                                {% else %}
                                <span class="status offline">
                                    <span class="status-dot"></span>
                                    Checking...
                                </span>
                                {% endif %}
                            </td>
                            <td><strong>{{ d.ip }}</strong></td>
                            <td><code>{{ d.mac }}</code></td>
                            <td>
                                <form method="POST" action="/setname" style="display: flex; gap: 8px;">
                                    <input type="hidden" name="mac" value="{{ d.mac }}">
                                    <input type="text" name="custom" value="{{ d.custom }}" placeholder="Device name">
                                    <button class="btn btn-small">Save</button>
                                </form>
                            </td>
                            <td>
                                <div class="device-actions">
                                    <form method="POST" action="/wake" style="display: inline;">
                                        <input type="hidden" name="mac" value="{{ d.mac }}">
                                        <button type="submit" class="btn btn-small btn-success">⚡ Wake</button>
                                    </form>
                                    <form method="POST" action="/deletedevice" style="display: inline;">
                                        <input type="hidden" name="mac" value="{{ d.mac }}">
                                        <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete this device?')">🗑️</button>
                                    </form>
                                </div>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            {% else %}
            <div class="empty-state">
                <div class="empty-state-icon">📡</div>
                <h3>No devices found</h3>
                <p>Click "Scan Network" to discover devices</p>
            </div>
            {% endif %}
        </div>
    </div>

    <script>
        let deferredPrompt;

        // PWA Install
        window.addEventListener('beforeinstallprompt', (e) => {
            e.preventDefault();
            deferredPrompt = e;
            document.getElementById('installBanner').classList.add('show');
        });

        function installPWA() {
            if (deferredPrompt) {
                deferredPrompt.prompt();
                deferredPrompt.userChoice.then((choiceResult) => {
                    deferredPrompt = null;
                    document.getElementById('installBanner').classList.remove('show');
                });
            }
        }

        function dismissInstall() {
            document.getElementById('installBanner').classList.remove('show');
            localStorage.setItem('installDismissed', 'true');
        }

        // Theme management
        function toggleTheme() {
            const html = document.documentElement;
            const currentTheme = html.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            html.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeIcon(newTheme);
        }

        function updateThemeIcon(theme) {
            const toggle = document.getElementById('themeToggle');
            toggle.textContent = theme === 'dark' ? '☀️' : '🌙';
        }

        // Load saved theme
        const savedTheme = localStorage.getItem('theme') || 'light';
        document.documentElement.setAttribute('data-theme', savedTheme);
        updateThemeIcon(savedTheme);

        // Check device status
        async function checkDeviceStatus() {
            const rows = document.querySelectorAll('#devicesBody tr');
            let onlineCount = 0;
            let offlineCount = 0;

            for (const row of rows) {
                const ip = row.dataset.ip;
                const statusCell = row.querySelector('.status');
                
                // Skip manual devices (no IP)
                if (ip === 'N/A') {
                    statusCell.className = 'status offline';
                    statusCell.innerHTML = '<span class="status-dot"></span>Manual';
                    offlineCount++;
                    continue;
                }
                
                try {
                    const response = await fetch(`/check_status?ip=${ip}`);
                    const data = await response.json();
                    
                    if (data.online) {
                        statusCell.className = 'status online';
                        statusCell.innerHTML = '<span class="status-dot"></span>Online';
                        onlineCount++;
                    } else {
                        statusCell.className = 'status offline';
                        statusCell.innerHTML = '<span class="status-dot"></span>Offline';
                        offlineCount++;
                    }
                } catch (error) {
                    statusCell.className = 'status offline';
                    statusCell.innerHTML = '<span class="status-dot"></span>Offline';
                    offlineCount++;
                }
            }

            document.getElementById('onlineDevices').textContent = onlineCount;
            document.getElementById('offlineDevices').textContent = offlineCount;
        }

        // Scan network with animation
        function scanNetwork() {
            const icon = document.getElementById('scanIcon');
            icon.style.display = 'inline-block';
            icon.style.animation = 'spin 0.8s linear infinite';
            window.location.href = '/scan';
        }

        // Show/hide add device form
        function showAddDevice() {
            document.getElementById('addDeviceForm').style.display = 'block';
        }

        function hideAddDevice() {
            document.getElementById('addDeviceForm').style.display = 'none';
        }

        // Check status on load
        if (document.getElementById('devicesBody')) {
            checkDeviceStatus();
            // Auto-refresh every 30 seconds
            setInterval(checkDeviceStatus, 30000);
        }

        // Service Worker Registration
        if ('serviceWorker' in navigator) {
            window.addEventListener('load', () => {
                navigator.serviceWorker.register('/sw.js')
                    .then(reg => console.log('Service Worker registered'))
                    .catch(err => console.log('Service Worker registration failed'));
            });
        }
    </script>
</body>
</html>
"""

# ---------------------- Device Scanner ----------------------
def scan_network():
    devices = []
    seen_macs = set()  # Prevent duplicates
    
    try:
        # Detect OS and use appropriate command
        import platform
        system = platform.system()
        
        if system == "Linux":
            # Linux: use ip neigh or arp
            try:
                output = subprocess.check_output(["ip", "neigh"], stderr=subprocess.DEVNULL).decode()
                # Linux ip neigh format: 192.168.1.1 dev eth0 lladdr aa:bb:cc:dd:ee:ff REACHABLE
                for line in output.splitlines():
                    match = re.search(r"(\d+\.\d+\.\d+\.\d+)\s+.*?\s+lladdr\s+([0-9a-f:]{17})", line, re.I)
                    if match:
                        ip = match.group(1)
                        mac = match.group(2).lower()
                        
                        if mac not in seen_macs:
                            seen_macs.add(mac)
                            
                            devices.append({
                                "ip": ip,
                                "mac": mac,
                                "custom": CUSTOM_NAMES.get(mac, "")
                            })
            except FileNotFoundError:
                # Fallback to arp command on Linux
                output = subprocess.check_output(["arp", "-n"], stderr=subprocess.DEVNULL).decode()
                for line in output.splitlines():
                    # Linux arp format: 192.168.1.1   ether   aa:bb:cc:dd:ee:ff   C   eth0
                    match = re.search(r"(\d+\.\d+\.\d+\.\d+)\s+\w+\s+([0-9a-f:]{17})", line, re.I)
                    if match:
                        ip = match.group(1)
                        mac = match.group(2).lower()
                        
                        if mac not in seen_macs:
                            seen_macs.add(mac)
                            
                            devices.append({
                                "ip": ip,
                                "mac": mac,
                                "custom": CUSTOM_NAMES.get(mac, "")
                            })
        
        elif system == "Windows":
            # Windows: use arp -a
            output = subprocess.check_output(["arp", "-a"], shell=True).decode()
            for line in output.splitlines():
                # Windows ARP format: 192.168.1.1       aa-bb-cc-dd-ee-ff     dynamic
                match = re.search(r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-f-]{17})", line, re.I)
                if match:
                    ip = match.group(1)
                    mac = match.group(2).replace('-', ':').lower()
                    
                    if mac not in seen_macs:
                        seen_macs.add(mac)
                        
                        devices.append({
                            "ip": ip,
                            "mac": mac,
                            "custom": CUSTOM_NAMES.get(mac, "")
                        })
        
        elif system == "Darwin":  # macOS
            # macOS: use arp -a
            output = subprocess.check_output(["arp", "-a"], stderr=subprocess.DEVNULL).decode()
            for line in output.splitlines():
                # macOS arp format: ? (192.168.1.1) at aa:bb:cc:dd:ee:ff on en0 ifscope [ethernet]
                match = re.search(r"\((\d+\.\d+\.\d+\.\d+)\) at ([0-9a-f:]{17})", line, re.I)
                if match:
                    ip = match.group(1)
                    mac = match.group(2).lower()
                    
                    if mac not in seen_macs:
                        seen_macs.add(mac)
                        
                        devices.append({
                            "ip": ip,
                            "mac": mac,
                            "custom": CUSTOM_NAMES.get(mac, "")
                        })
    
    except Exception as e:
        print(f"Scan error: {e}")
    
    return devices

def get_all_devices():
    """Get all devices including scanned and manually added ones"""
    # Get scanned devices
    scanned = scan_network()
    scanned_macs = {d['mac'] for d in scanned}
    
    # Add manually added devices that weren't found in scan
    all_devices = scanned.copy()
    for mac, name in CUSTOM_NAMES.items():
        if mac not in scanned_macs and name:  # Only show manual devices with names
            all_devices.append({
                "ip": "N/A",
                "mac": mac,
                "custom": name
            })
    
    return all_devices

# ---------------------- Wake Function ----------------------
def wake(mac):
    """Send Wake-on-LAN magic packet"""
    try:
        # Convert MAC to bytes
        mac_address = mac.replace(':', '').replace('-', '')
        mac_bytes = bytes.fromhex(mac_address)
        
        # Create magic packet (6 bytes of FF + 16 repetitions of MAC)
        magic_packet = b'\xff' * 6 + mac_bytes * 16
        
        # Send via UDP broadcast
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.sendto(magic_packet, ('255.255.255.255', 9))
        sock.close()
        return True
    except Exception as e:
        print(f"Wake error: {e}")
        return False

# ---------------------- Status Check ----------------------
def check_device_online(ip, timeout=1):
    """Check if device responds to ping"""
    try:
        import platform
        system = platform.system()
        
        if system == "Windows":
            # Windows: ping -n 1 -w 1000 IP
            result = subprocess.run(
                ["ping", "-n", "1", "-w", str(timeout * 1000), ip],
                capture_output=True,
                timeout=timeout + 1
            )
        else:
            # Linux/macOS: ping -c 1 -W 1 IP
            result = subprocess.run(
                ["ping", "-c", "1", "-W", str(timeout), ip],
                capture_output=True,
                timeout=timeout + 1
            )
        
        return result.returncode == 0
    except:
        return False

# ---------------------- Routes ----------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password")
        if password == ADMIN_PASSWORD:
            session['logged_in'] = True
            session.permanent = True
            return redirect("/")
        else:
            return render_template_string(LOGIN_TEMPLATE, error="Invalid password")
    return render_template_string(LOGIN_TEMPLATE)

@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect("/login")

@app.route("/")
@login_required
def home():
    devices = get_all_devices()
    return render_template_string(TEMPLATE, devices=devices)

@app.route("/scan")
@login_required
def scan_now():
    return redirect("/")

@app.route("/wake", methods=["POST"])
@login_required
def wake_device():
    mac = request.form.get("mac")
    if mac:
        wake(mac)
    return redirect("/")

@app.route("/setname", methods=["POST"])
@login_required
def set_name():
    mac = request.form.get("mac")
    custom = request.form.get("custom", "")

    if mac:
        CUSTOM_NAMES[mac] = custom
        with open(CUSTOM_FILE, "w") as f:
            json.dump(CUSTOM_NAMES, f, indent=2)

    return redirect("/")

@app.route("/adddevice", methods=["POST"])
@login_required
def add_device():
    mac = request.form.get("mac", "").lower().strip()
    custom = request.form.get("custom", "").strip()
    
    if mac and custom:
        # Normalize MAC address format
        mac = mac.replace('-', ':')
        CUSTOM_NAMES[mac] = custom
        with open(CUSTOM_FILE, "w") as f:
            json.dump(CUSTOM_NAMES, f, indent=2)
    
    return redirect("/")

@app.route("/deletedevice", methods=["POST"])
@login_required
def delete_device():
    mac = request.form.get("mac")
    
    if mac and mac in CUSTOM_NAMES:
        del CUSTOM_NAMES[mac]
        with open(CUSTOM_FILE, "w") as f:
            json.dump(CUSTOM_NAMES, f, indent=2)
    
    return redirect("/")

@app.route("/check_status")
@login_required
def check_status():
    ip = request.args.get("ip")
    if ip:
        online = check_device_online(ip)
        return jsonify({"online": online})
    return jsonify({"online": False})

# ---------------------- PWA Routes ----------------------
@app.route("/manifest.json")
def manifest():
    return jsonify({
        "name": "Wake-on-LAN Manager",
        "short_name": "WOL Manager",
        "description": "Remote Wake-on-LAN Device Management",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0f172a",
        "theme_color": "#6366f1",
        "orientation": "portrait-primary",
        "icons": [
            {
                "src": "/static/icon-192.svg",
                "sizes": "192x192",
                "type": "image/svg+xml",
                "purpose": "any maskable"
            },
            {
                "src": "/static/icon-512.svg",
                "sizes": "512x512",
                "type": "image/svg+xml",
                "purpose": "any maskable"
            }
        ]
    })

@app.route("/sw.js")
def service_worker():
    sw_code = """
const CACHE_NAME = 'wol-manager-v1';
const urlsToCache = [
  '/',
  '/manifest.json'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(urlsToCache))
  );
});

self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request)
      .then(response => response || fetch(event.request))
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(cacheNames => {
      return Promise.all(
        cacheNames.map(cacheName => {
          if (cacheName !== CACHE_NAME) {
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
});
"""
    return sw_code, 200, {'Content-Type': 'application/javascript'}

# ---------------------- Start App ----------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
