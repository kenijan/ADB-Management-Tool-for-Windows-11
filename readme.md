# ADB Management Tool for Windows 11

A comprehensive Android Debug Bridge (ADB) management tool with graphical interface features, designed specifically for Windows 11. This tool simplifies ADB operations with a user-friendly menu system and advanced features.

![Platform](https://img.shields.io/badge/Platform-Windows%252011-blue)
![Python](https://img.shields.io/badge/Python-3.6%252B-green)
![ADB](https://img.shields.io/badge/ADB-Required-orange)

---

## ✨ Features

### 📱 Device Management
- List connected devices  
- Show device model and manufacturer  
- Battery information  
- Process monitoring  
- System properties viewer  

### 🔄 Reboot Options
- Normal reboot  
- Reboot to recovery mode  
- Reboot to bootloader  

### 📦 Package Management
- App Finder: Search for installed apps by name  
- Quick Uninstall: Fast app removal with multiple options  
- List all/system/third-party packages  
- Enable/disable packages  
- Clear app data  
- Find Facebook, Google, and bloatware apps  

### 📲 APK Installation
- Install APK files  
- Reinstall while keeping data  

### 📁 File Transfer
- Push files to device  
- Pull files from device  
- Browse device files  

### 📸 Screenshot & Recording
- Take screenshots  
- Screen recording with custom duration  
- Pull latest screenshots  

### 📊 System Information
- Device model and Android version  
- Build number and manufacturer  
- Battery status  
- Storage and memory info  

### 📡 Wireless ADB
- Enable TCP/IP mode  
- Connect via IP address  
- Manage wireless connections  

### 🪵 Logcat Viewer
- Real-time log monitoring  
- Filter by main/system/crash logs  

### 🚀 ADB Shell
- Interactive shell access  
- Direct command execution  

---

## 🚀 Installation

### Prerequisites
- Python 3.6 or higher  
- ADB installed and in PATH  
- Windows 11  

### Setup
1. Clone or download the script:  
```bash
git clone <repository-url>
cd adb-management-tool```

2. Install requirements (if any):
```bash
pip install -r requirements.txt


Ensure ADB is properly configured:

Install Android SDK Platform Tools

Add to PATH environment variable

Verify with adb --version in Command Prompt