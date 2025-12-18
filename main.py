"""
ADB Management Tool for Windows 11
Author: Python ADB Manager
Version: 2.0
Added: App Finder and Quick Uninstall features
"""

import os
import sys
import subprocess
import time
import platform
from datetime import datetime

# RGB Color function
def rgb(r, g, b, text):
    return f"\033[38;2;{r};{g};{b}m{text}\033[0m"

class ADBManager:
    def __init__(self):
        self.current_device = None
        self.wireless_mode = False
        self.wireless_ip = None
        self.is_running = True
        
        # Check if Windows 11
        self.check_platform()
        
        # Check if ADB is available
        self.check_adb()
    
    def check_platform(self):
        """Check if running on Windows 11"""
        if platform.system() != "Windows":
            print(rgb(255, 0, 0, "Error: This tool is designed for Windows 11 only!"))
            sys.exit(1)
        
        print(rgb(0, 200, 255, f"Platform: {platform.system()} {platform.version()}"))
    
    def check_adb(self):
        """Check if ADB is accessible"""
        try:
            result = subprocess.run(['adb', '--version'], 
                                  capture_output=True, 
                                  text=True, 
                                  shell=True)
            if result.returncode == 0:
                print(rgb(0, 255, 0, "✓ ADB is available"))
                version_line = result.stdout.split('\n')[0]
                print(rgb(0, 200, 255, f"  {version_line}"))
            else:
                print(rgb(255, 255, 0, "⚠ ADB may not be properly configured"))
        except FileNotFoundError:
            print(rgb(255, 0, 0, "Error: ADB not found! Please ensure:"))
            print(rgb(255, 255, 0, "  1. ADB is installed on your system"))
            print(rgb(255, 255, 0, "  2. ADB is in your PATH environment variable"))
            print(rgb(255, 255, 0, "  3. You can run 'adb' from Command Prompt"))
            sys.exit(1)
    
    def run_command(self, command, show_output=True, capture=True):
        """Run ADB command and handle output"""
        try:
            if self.current_device:
                command = command.replace('adb ', f'adb -s {self.current_device} ')
            
            if show_output:
                print(rgb(255, 255, 0, f"Executing: {command}"))
            
            if capture:
                result = subprocess.run(command, 
                                      shell=True, 
                                      capture_output=True, 
                                      text=True)
                
                if result.returncode == 0:
                    if show_output and result.stdout:
                        print(rgb(0, 255, 0, result.stdout))
                    return True, result.stdout
                else:
                    if show_output and result.stderr:
                        print(rgb(255, 0, 0, f"Error: {result.stderr}"))
                    return False, result.stderr
            else:
                subprocess.run(command, shell=True)
                return True, ""
                
        except Exception as e:
            print(rgb(255, 0, 0, f"Exception: {str(e)}"))
            return False, str(e)
    
    def clear_screen(self):
        """Clear terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self):
        """Print colorful header"""
        self.clear_screen()
        
        print(rgb(100, 200, 255, "="*60))
        print(rgb(255, 100, 255, " "*20 + "ADB MANAGEMENT TOOL"))
        print(rgb(100, 200, 255, "="*60))
        
        device_status = self.current_device if self.current_device else 'Not Selected'
        wireless_status = 'Active' if self.wireless_mode else 'Inactive'
        
        print(rgb(255, 255, 100, f"Current Device: ") + rgb(100, 255, 100, device_status))
        print(rgb(255, 255, 100, f"Wireless Mode: ") + rgb(100, 255, 100, wireless_status))
        
        if self.wireless_ip:
            print(rgb(255, 255, 100, f"Wireless IP: ") + rgb(100, 255, 100, self.wireless_ip))
        
        print(rgb(100, 200, 255, "="*60))
    
    def select_device(self):
        """Show connected devices and let user select one"""
        self.print_header()
        print(rgb(0, 200, 255, "\n📱 Available Devices:"))
        print(rgb(0, 150, 255, "-"*40))
        
        success, output = self.run_command('adb devices', show_output=False)
        
        if not success:
            print(rgb(255, 0, 0, "Failed to get device list"))
            return False
        
        devices = []
        lines = output.strip().split('\n')
        
        if len(lines) <= 1:
            print(rgb(255, 255, 0, "No devices connected!"))
            print(rgb(0, 200, 255, "\nPlease connect a device via USB or"))
            print(rgb(0, 200, 255, "use Wireless ADB connection option"))
            input("\n" + rgb(255, 255, 0, "Press Enter to continue..."))
            return False
        
        for i, line in enumerate(lines[1:]):
            if line.strip():
                device_id = line.split('\t')[0]
                status = line.split('\t')[1] if '\t' in line else 'unknown'
                devices.append(device_id)
                
                if 'device' in status:
                    status_display = rgb(0, 255, 0, f"({status})")
                elif 'offline' in status:
                    status_display = rgb(255, 100, 0, f"({status})")
                else:
                    status_display = rgb(255, 0, 0, f"({status})")
                
                print(f"{rgb(255, 255, 255, f'[{i+1}]')} {device_id} {status_display}")
        
        if not devices:
            print(rgb(255, 255, 0, "No active devices found!"))
            input("\n" + rgb(255, 255, 0, "Press Enter to continue..."))
            return False
        
        print(rgb(0, 150, 255, "-"*40))
        choice = input("\n" + rgb(255, 255, 255, "Select device number (or 0 to cancel): "))
        
        try:
            choice_num = int(choice)
            if choice_num == 0:
                return False
            elif 1 <= choice_num <= len(devices):
                self.current_device = devices[choice_num - 1]
                print(rgb(0, 255, 0, f"✓ Selected device: {self.current_device}"))
                return True
            else:
                print(rgb(255, 0, 0, "Invalid selection!"))
                return False
        except ValueError:
            print(rgb(255, 0, 0, "Please enter a valid number!"))
            return False
    
    def show_main_menu(self):
        """Display main menu"""
        self.print_header()
        
        menu_items = [
            ("1.  📱 Device Management", ( 133, 107, 106)),
            ("2.  🔄 Reboot Options", (133, 107, 106)),
            ("3.  📦 Package Management", (133, 107, 106)),
            ("4.  📲 Install APK", (133, 107, 106)),
            ("5.  📁 File Transfer", (133, 107, 106)),
            ("6.  📸 Screenshot & Recording", (133, 107, 106)),
            ("7.  📊 System Information", (133, 107, 106)),
            ("8. 📡 Wireless ADB", (133, 107, 106)),
            ("9. 🪵 Logcat Viewer", (133, 107, 106)),
            ("10. 🚀 ADB Shell", (133, 107, 106)),
            ("11. 🔄 Select/Change Device", (133, 107, 106)),
            ("0.  ❌ Exit", (133, 107, 106))
        ]
        
        print("\n" + rgb(255, 100, 255, "🏠 MAIN MENU:"))
        print(rgb(100, 200, 255, "="*60))
        
        for text, color in menu_items:
            r, g, b = color
            print(rgb(r, g, b, text))
        
        print(rgb(100, 200, 255, "="*60))
    
    def device_management_menu(self):
        """Device management submenu"""
        while True:
            self.print_header()
            print("\n" + rgb(255, 100, 255, "📱 DEVICE MANAGEMENT:"))
            print(rgb(100, 200, 255, "-"*40))
            
            options = [
                ("1. List connected devices", (200, 255, 200)),
                ("2. Show device model", (200, 200, 255)),
                ("3. Battery information", (255, 255, 150)),
                ("4. Process monitoring (top)", (255, 200, 150)),
                ("5. System properties", (200, 255, 255)),
                ("0. Back to Main Menu", (255, 150, 150))
            ]
            
            for text, color in options:
                r, g, b = color
                print(rgb(r, g, b, text))
            
            print(rgb(100, 200, 255, "-"*40))
            
            choice = input("\n" + rgb(255, 255, 255, "Select option: "))
            
            if choice == "1":
                self.run_command("adb devices")
                self.pause_continue()
            elif choice == "2":
                self.run_command("adb shell getprop ro.product.model")
                self.pause_continue()
            elif choice == "3":
                self.run_command("adb shell dumpsys battery")
                self.pause_continue()
            elif choice == "4":
                print(rgb(255, 255, 0, "Press Ctrl+C to stop process monitoring..."))
                try:
                    self.run_command("adb shell top -n 10", capture=False)
                except KeyboardInterrupt:
                    print("\n" + rgb(255, 255, 0, "Process monitoring stopped."))
                self.pause_continue()
            elif choice == "5":
                self.run_command("adb shell getprop")
                self.pause_continue()
            elif choice == "0":
                break
            else:
                print(rgb(255, 0, 0, "Invalid option!"))
                time.sleep(1)
    
    def reboot_menu(self):
        """Reboot options submenu"""
        while True:
            self.print_header()
            print("\n" + rgb(255, 100, 255, "🔄 REBOOT OPTIONS:"))
            print(rgb(100, 200, 255, "-"*40))
            
            options = [
                ("1. Normal Reboot", (200, 255, 200)),
                ("2. Reboot to Recovery", (255, 200, 100)),
                ("3. Reboot to Bootloader", (255, 150, 100)),
                ("0. Back to Main Menu", (255, 150, 150))
            ]
            
            for text, color in options:
                r, g, b = color
                print(rgb(r, g, b, text))
            
            print(rgb(100, 200, 255, "-"*40))
            
            choice = input("\n" + rgb(255, 255, 255, "Select option: "))
            
            if choice in ["1", "2", "3"]:
                confirm = input(rgb(255, 255, 0, "Are you sure you want to reboot? (y/N): "))
                if confirm.lower() == 'y':
                    if choice == "1":
                        self.run_command("adb reboot")
                        print(rgb(0, 255, 0, "Device rebooting..."))
                    elif choice == "2":
                        self.run_command("adb reboot recovery")
                        print(rgb(0, 255, 0, "Rebooting to recovery..."))
                    elif choice == "3":
                        self.run_command("adb reboot bootloader")
                        print(rgb(0, 255, 0, "Rebooting to bootloader..."))
                else:
                    print(rgb(255, 255, 0, "Reboot cancelled."))
                self.pause_continue()
            elif choice == "0":
                break
            else:
                print(rgb(255, 0, 0, "Invalid option!"))
                time.sleep(1)
    
    def package_management_menu(self):
        """Package management submenu"""
        while True:
            self.print_header()
            print("\n" + rgb(255, 100, 255, "📦 PACKAGE MANAGEMENT:"))
            print(rgb(100, 200, 255, "-"*40))
            
            options = [
                ("1. List all packages", (200, 255, 200)),
                ("2. List system packages", (150, 200, 255)),
                ("3. List third-party packages", (200, 200, 255)),
                ("4. Search for app", (255, 200, 150)),  # NEW: Search app
                ("5. Enable & disabled package", (255, 255, 150)),
                ("6. Clear app data", (255, 200, 150)),
                ("0. Back to Main Menu", (255, 150, 150))
            ]
            
            for text, color in options:
                r, g, b = color
                print(rgb(r, g, b, text))
            
            print(rgb(100, 200, 255, "-"*40))
            
            choice = input("\n" + rgb(255, 255, 255, "Select option: "))
            
            if choice == "1":
                self.run_command("adb shell pm list packages")
                self.pause_continue()
            elif choice == "2":
                self.run_command("adb shell pm list packages -s")
                self.pause_continue()
            elif choice == "3":
                self.run_command("adb shell pm list packages -3")
                self.pause_continue()
            elif choice == "4":  # NEW: Search app
                self.search_app()
                self.pause_continue()
            elif choice == "5":
                self.enable_package()
                self.pause_continue()
            elif choice == "6":
                self.clear_app_data()
                self.pause_continue()
            elif choice == "0":
                break
            else:
                print(rgb(255, 0, 0, "Invalid option!"))
                time.sleep(1)
    
    def search_app(self):
        """Search for apps by name"""
        print(rgb(200, 200, 100, "\n🔍 APP SEARCH"))
        print(rgb(200, 200, 100, "-"*40))
        
        search_term = input(rgb(255, 255, 200, "Enter app name to search (e.g., facebook, chrome): ")).strip()
        
        if not search_term:
            print(rgb(255, 255, 0, "No search term provided!"))
            return
        
        print(rgb(255, 255, 100, f"\nSearching for '{search_term}'..."))
        
        # Search in all packages
        success, output = self.run_command("adb shell pm list packages", show_output=False)
        
        if success and output:
            packages = [p.replace('package:', '').strip() for p in output.split('\n') if p]
            found_packages = []
            
            for package in packages:
                if search_term.lower() in package.lower():
                    found_packages.append(package)
            
            if found_packages:
                print(rgb(0, 255, 0, f"\nFound {len(found_packages)} package(s):"))
                print(rgb(150, 200, 255, "-"*40))
                
                for i, package in enumerate(found_packages[:20]):  # Show first 20
                    print(rgb(255, 255, 200, f"  {i+1}. {package}"))
                
                if len(found_packages) > 20:
                    print(rgb(255, 255, 0, f"  ... and {len(found_packages)-20} more"))
                
                print(rgb(150, 200, 255, "-"*40))
                
                # Ask if user wants to uninstall
                uninstall_choice = input(rgb(255, 255, 200, "\nUninstall any of these? (y/N): ")).lower()
                
                if uninstall_choice == 'y':
                    package_num = input(rgb(255, 255, 200, "Enter package number to uninstall: ")).strip()
                    
                    try:
                        package_idx = int(package_num) - 1
                        if 0 <= package_idx < len(found_packages):
                            package_to_remove = found_packages[package_idx]
                            self.quick_uninstall(package_to_remove)
                        else:
                            print(rgb(255, 0, 0, "Invalid package number!"))
                    except ValueError:
                        print(rgb(255, 0, 0, "Please enter a valid number!"))
            else:
                print(rgb(255, 255, 0, f"\nNo packages found containing '{search_term}'"))
        else:
            print(rgb(255, 0, 0, "Failed to get package list!"))
    
    def enable_package(self):
        """Enable a disabled package"""
        package = input(rgb(13, 249, 179, "Enable [e] disabled [d] : ")).strip()
        if package == 'd':
            self.run_command(f"adb shell pm list packages -d")
        elif package == 'e':
            self.run_command(f"adb shell pm list packages -e")
        else:
            print(rgb(255,0,0,' Invalid input'))
    def clear_app_data(self):
        """Clear app data for a package"""
        package = input(rgb(255, 255, 255, "Enter package name to clear data: ")).strip()
        if package:
            confirm = input(rgb(255, 255, 0, f"Clear all data for {package}? (y/N): "))
            if confirm.lower() == 'y':
                self.run_command(f"adb shell pm clear {package}")
    
    def install_apk_menu(self):
        """Install APK submenu"""
        self.print_header()
        print("\n" + rgb(255, 100, 255, "📲 INSTALL APK:"))
        print(rgb(100, 200, 255, "-"*40))
        
        apk_path = input(rgb(255, 255, 255, "Enter APK file path: ")).strip()
        
        if not apk_path:
            print(rgb(255, 255, 0, "No path provided!"))
            self.pause_continue()
            return
        
        if not os.path.exists(apk_path):
            print(rgb(255, 0, 0, f"File not found: {apk_path}"))
            self.pause_continue()
            return
        
        print("\n" + rgb(255, 255, 255, "Install options:"))
        print(rgb(100, 200, 255, "1. Normal install"))
        print(rgb(100, 200, 255, "2. Reinstall (keep data)"))
        
        option = input("\n" + rgb(255, 255, 255, "Select option: "))
        
        if option == "1":
            self.run_command(f"adb install \"{apk_path}\"")
        elif option == "2":
            self.run_command(f"adb install -r \"{apk_path}\"")
        else:
            print(rgb(255, 0, 0, "Invalid option!"))
        
        self.pause_continue()

    def find_and_uninstall_app(self):
        """Find app by name and uninstall it"""
        print(rgb(255, 150, 100, "\n🔍 FIND AND UNINSTALL APP"))
        print(rgb(255, 150, 100, "-"*40))
        
        app_name = input(rgb(255, 255, 200, "Enter app name to find (e.g., facebook): ")).strip()
        
        if not app_name:
            print(rgb(255, 255, 0, "No app name provided!"))
            return
        
        print(rgb(255, 255, 100, f"\nSearching for '{app_name}'..."))
        
        # Search in all packages
        success, output = self.run_command("adb shell pm list packages", show_output=False)
        
        if success and output:
            packages = [p.replace('package:', '').strip() for p in output.split('\n') if p]
            matching_packages = []
            
            for package in packages:
                if app_name.lower() in package.lower():
                    matching_packages.append(package)
            
            if not matching_packages:
                print(rgb(255, 255, 0, f"No apps found with '{app_name}' in package name"))
                
                # Try alternative search
                print(rgb(255, 255, 100, "\nTrying alternative search in third-party apps..."))
                success2, output2 = self.run_command("adb shell pm list packages -3", show_output=False)
                
                if success2 and output2:
                    packages3 = [p.replace('package:', '').strip() for p in output2.split('\n') if p]
                    matching_packages3 = []
                    
                    for package in packages3:
                        if app_name.lower() in package.lower():
                            matching_packages3.append(package)
                    
                    if matching_packages3:
                        print(rgb(0, 255, 0, f"Found in third-party apps:"))
                        for i, package in enumerate(matching_packages3):
                            print(rgb(255, 255, 200, f"  {i+1}. {package}"))
                        matching_packages = matching_packages3
                    else:
                        print(rgb(255, 0, 0, f"No apps found with '{app_name}'"))
                        return
            
            if matching_packages:
                print(rgb(0, 255, 0, f"\nFound {len(matching_packages)} app(s):"))
                print(rgb(150, 200, 255, "-"*40))
                
                for i, package in enumerate(matching_packages):
                    color = rgb(150 + i*10, 200 - i*5, 150 + i*5, f"{i+1}. {package}")
                    print(f"  {color}")
                
                print(rgb(150, 200, 255, "-"*40))
                
                # Let user select which to uninstall
                selection = input(rgb(255, 255, 200, "\nEnter app number to uninstall (or 0 to cancel): ")).strip()
                
                try:
                    selection_num = int(selection)
                    if selection_num == 0:
                        print(rgb(255, 255, 0, "Cancelled"))
                        return
                    elif 1 <= selection_num <= len(matching_packages):
                        selected_package = matching_packages[selection_num - 1]
                        print(rgb(255, 200, 100, f"\nSelected: {selected_package}"))
                        self.quick_uninstall(selected_package)
                    else:
                        print(rgb(255, 0, 0, "Invalid selection!"))
                except ValueError:
                    print(rgb(255, 0, 0, "Please enter a valid number!"))
        else:
            print(rgb(255, 0, 0, "Failed to get package list!"))
    
    def quick_uninstall(self, package_name):
        """Quick uninstall with options"""
        print(rgb(200, 100, 100, f"\n⚠ UNINSTALL OPTIONS FOR: {package_name}"))
        print(rgb(200, 100, 100, "-"*40))
        
        options = [
            "1. Uninstall for current user only (Safe)",
            "2. Uninstall completely (Requires root)",
            "3. Cancel"
        ]
        
        for i, option in enumerate(options):
            if "Cancel" in option:
                print(rgb(255, 255, 0, f"  {i+1}. {option}"))
            elif "Safe" in option:
                print(rgb(100, 255, 100, f"  {i+1}. {option}"))
            else:
                print(rgb(255, 100, 100, f"  {i+1}. {option}"))
        
        print(rgb(200, 100, 100, "-"*40))
        
        choice = input(rgb(255, 255, 200, "\nSelect option: ")).strip()
        
        if choice == "1":
            confirm = input(rgb(255, 255, 0, f"Uninstall {package_name} for current user? (y/N): "))
            if confirm.lower() == 'y':
                self.run_command(f"adb shell pm uninstall --user 0 {package_name}")
        elif choice == "2":
            confirm = input(rgb(255, 0, 0, f"⚠ COMPLETELY uninstall {package_name}? (y/N): "))
            if confirm.lower() == 'y':
                self.run_command(f"adb uninstall {package_name}")
        elif choice == "3":
            print(rgb(255, 255, 0, "Uninstall cancelled"))
        else:
            print(rgb(255, 0, 0, "Invalid option!"))
    
    def uninstall_app(self):
        """Uninstall an app completely"""
        package = input(rgb(255, 255, 255, "Enter package name to uninstall: ")).strip()
        if package:
            confirm = input(rgb(255, 0, 0, f"⚠ Uninstall {package} completely? (y/N): "))
            if confirm.lower() == 'y':
                self.run_command(f"adb uninstall {package}")
    
    def uninstall_for_user_zero(self):
        """Uninstall app for user 0 only"""
        package = input(rgb(255, 255, 255, "Enter package name (user 0 only): ")).strip()
        if package:
            confirm = input(rgb(255, 255, 0, f"Uninstall {package} for current user only? (y/N): "))
            if confirm.lower() == 'y':
                self.run_command(f"adb shell pm uninstall --user 0 {package}")
    
    def list_then_uninstall(self):
        """List packages then uninstall"""
        print(rgb(100, 200, 255, "\nFetching packages..."))
        success, output = self.run_command("adb shell pm list packages -3", show_output=False)
        
        if success and output:
            packages = [p.replace('package:', '').strip() for p in output.split('\n') if p]
            print("\n" + rgb(0, 255, 0, "Third-party packages:"))
            print(rgb(100, 200, 255, "-"*40))
            
            for i, package in enumerate(packages[:20]):
                print(rgb(150 + i*5, 200 - i*5, 150 + i*5, f"{i+1}. {package}"))
            
            if len(packages) > 20:
                print(rgb(255, 255, 0, f"... and {len(packages)-20} more"))
            
            print(rgb(100, 200, 255, "-"*40))
            package = input("\n" + rgb(255, 255, 255, "Enter package name to uninstall: ")).strip()
            
            if package:
                confirm = input(rgb(255, 0, 0, f"Uninstall {package}? (y/N): "))
                if confirm.lower() == 'y':
                    self.run_command(f"adb uninstall {package}")
        else:
            print(rgb(255, 255, 0, "No packages found or error fetching list."))
    
    def search_and_remove_specific(self):
        """Search for specific app and remove"""
        app_name = input(rgb(255, 255, 200, "Enter app name to search: ")).strip()
        if not app_name:
            print(rgb(255, 255, 0, "No app name provided!"))
            return
        
        print(rgb(255, 255, 100, f"\nSearching for '{app_name}'..."))
        
        # Try different search methods
        search_patterns = [
            f"adb shell pm list packages | grep -i {app_name}",
            f"adb shell pm list packages -3 | grep -i {app_name}",
            f"adb shell pm list packages -s | grep -i {app_name}"
        ]
        
        found_packages = []
        
        for pattern in search_patterns:
            success, output = self.run_command(pattern, show_output=False)
            if success and output:
                packages = [p.replace('package:', '').strip() for p in output.split('\n') if p]
                found_packages.extend(packages)
        
        # Remove duplicates
        found_packages = list(set(found_packages))
        
        if found_packages:
            print(rgb(0, 255, 0, f"\nFound {len(found_packages)} package(s):"))
            print(rgb(150, 200, 255, "-"*40))
            
            for i, package in enumerate(found_packages):
                print(rgb(255, 255, 200, f"  {i+1}. {package}"))
            
            print(rgb(150, 200, 255, "-"*40))
            
            # Offer removal
            remove = input(rgb(255, 255, 200, "\nRemove any of these? (y/N): ")).lower()
            
            if remove == 'y':
                selection = input(rgb(255, 255, 200, "Enter package number (or 'all' for all): ")).strip()
                
                if selection.lower() == 'all':
                    confirm = input(rgb(255, 0, 0, f"Remove ALL {len(found_packages)} packages? (y/N): "))
                    if confirm.lower() == 'y':
                        for package in found_packages:
                            print(rgb(255, 200, 100, f"Removing {package}..."))
                            self.run_command(f"adb shell pm uninstall --user 0 {package}")
                else:
                    try:
                        idx = int(selection) - 1
                        if 0 <= idx < len(found_packages):
                            self.quick_uninstall(found_packages[idx])
                        else:
                            print(rgb(255, 0, 0, "Invalid number!"))
                    except ValueError:
                        print(rgb(255, 0, 0, "Invalid input!"))
        else:
            print(rgb(255, 255, 0, f"No packages found containing '{app_name}'"))
    
    def find_facebook_apps(self):
        """Find all Facebook-related apps"""
        print(rgb(100, 150, 255, "\n🔍 FINDING FACEBOOK APPS"))
        print(rgb(100, 150, 255, "-"*40))
        
        facebook_keywords = ['facebook', 'fb', 'instagram', 'whatsapp', 'messenger']
        
        all_packages = []
        for keyword in facebook_keywords:
            success, output = self.run_command(f"adb shell pm list packages | grep -i {keyword}", show_output=False)
            if success and output:
                packages = [p.replace('package:', '').strip() for p in output.split('\n') if p]
                all_packages.extend(packages)
        
        # Remove duplicates
        all_packages = list(set(all_packages))
        
        if all_packages:
            print(rgb(0, 255, 0, f"\nFound {len(all_packages)} Facebook-related app(s):"))
            print(rgb(150, 200, 255, "-"*40))
            
            for i, package in enumerate(all_packages):
                color = rgb(255 - i*10, 150 - i*5, 200 - i*5, f"{i+1}. {package}")
                print(f"  {color}")
            
            print(rgb(150, 200, 255, "-"*40))
            
            # Common Facebook packages
            common_fb = {
                'com.facebook.katana': 'Facebook Main',
                'com.facebook.orca': 'Facebook Messenger',
                'com.facebook.lite': 'Facebook Lite',
                'com.facebook.system': 'Facebook System',
                'com.facebook.appmanager': 'Facebook App Manager',
                'com.instagram.android': 'Instagram'
            }
            
            print(rgb(255, 200, 100, "\nCommon Facebook packages:"))
            for package, name in common_fb.items():
                if package in all_packages:
                    print(rgb(255, 150, 150, f"  ✓ {name}: {package}"))
                else:
                    print(rgb(150, 150, 150, f"  ✗ {name}: {package}"))
            
            # Offer removal
            remove = input(rgb(255, 255, 200, "\nRemove Facebook apps? (y/N): ")).lower()
            
            if remove == 'y':
                print(rgb(200, 100, 100, "\n⚠ WARNING: Removing system Facebook apps may cause issues!"))
                print(rgb(200, 100, 100, "Use 'Uninstall for current user only' for safety."))
                
                for package in all_packages:
                    print(rgb(255, 200, 100, f"\nApp: {package}"))
                    user_choice = input(rgb(255, 255, 200, f"Remove {package}? (y/N/skip): ")).lower()
                    
                    if user_choice == 'y':
                        self.run_command(f"adb shell pm uninstall --user 0 {package}")
                    elif user_choice == 'skip':
                        print(rgb(255, 255, 0, "Skipped"))
                        continue
        else:
            print(rgb(255, 255, 0, "No Facebook apps found!"))
    
    def find_google_apps(self):
        """Find Google apps"""
        print(rgb(100, 150, 255, "\n🔍 FINDING GOOGLE APPS"))
        print(rgb(100, 150, 255, "-"*40))
        
        success, output = self.run_command("adb shell pm list packages | grep -i google", show_output=False)
        
        if success and output:
            packages = [p.replace('package:', '').strip() for p in output.split('\n') if p]
            
            if packages:
                print(rgb(0, 255, 0, f"\nFound {len(packages)} Google app(s):"))
                print(rgb(150, 200, 255, "-"*40))
                
                for i, package in enumerate(packages[:15]):  # Show first 15
                    print(rgb(255, 255, 200, f"  {i+1}. {package}"))
                
                if len(packages) > 15:
                    print(rgb(255, 255, 0, f"  ... and {len(packages)-15} more"))
                
                print(rgb(150, 200, 255, "-"*40))
                
                # Warning about removing Google apps
                print(rgb(255, 100, 100, "\n⚠ WARNING: Removing Google apps may break functionality!"))
                print(rgb(255, 100, 100, "Some Google apps are required for Play Store and services."))
                
                remove = input(rgb(255, 255, 200, "\nContinue with removal? (y/N): ")).lower()
                
                if remove == 'y':
                    for package in packages[:5]:  # Limit to first 5 for safety
                        print(rgb(255, 200, 100, f"\nApp: {package}"))
                        if 'gms' in package or 'play' in package:
                            print(rgb(255, 0, 0, "  ⚠ Critical app! Skipping..."))
                            continue
                        
                        user_choice = input(rgb(255, 255, 200, f"Remove {package}? (y/N): ")).lower()
                        if user_choice == 'y':
                            self.run_command(f"adb shell pm uninstall --user 0 {package}")
            else:
                print(rgb(255, 255, 0, "No Google apps found!"))
        else:
            print(rgb(255, 0, 0, "Failed to search for Google apps!"))
    
    def find_bloatware(self):
        """Find common bloatware"""
        print(rgb(100, 150, 255, "\n🔍 FINDING BLOATWARE"))
        print(rgb(100, 150, 255, "-"*40))
        
        bloatware_keywords = [
            'facebook', 'fb', 'instagram', 'whatsapp',
            'amazon', 'alexa',
            'netflix', 'spotify', 'primevideo',
            'microsoft', 'office', 'outlook',
            'linkedin', 'twitter', 'tiktok',
            'ucbrowser', 'cleanmaster', 'cmsecurity'
        ]
        
        found_packages = []
        
        for keyword in bloatware_keywords:
            success, output = self.run_command(f"adb shell pm list packages -3 | grep -i {keyword}", show_output=False)
            if success and output:
                packages = [p.replace('package:', '').strip() for p in output.split('\n') if p]
                found_packages.extend(packages)
        
        # Remove duplicates
        found_packages = list(set(found_packages))
        
        if found_packages:
            print(rgb(0, 255, 0, f"\nFound {len(found_packages)} potential bloatware app(s):"))
            print(rgb(150, 200, 255, "-"*40))
            
            categories = {}
            for package in found_packages:
                category = "Other"
                if 'facebook' in package.lower():
                    category = "Facebook"
                elif 'amazon' in package.lower():
                    category = "Amazon"
                elif 'microsoft' in package.lower():
                    category = "Microsoft"
                elif 'clean' in package.lower() or 'security' in package.lower():
                    category = "Cleaner/Security"
                
                if category not in categories:
                    categories[category] = []
                categories[category].append(package)
            
            for category, packages in categories.items():
                print(rgb(255, 200, 100, f"\n{category}:"))
                for package in packages:
                    print(rgb(255, 255, 200, f"  • {package}"))
            
            print(rgb(150, 200, 255, "-"*40))
            
            # Offer batch removal
            remove = input(rgb(255, 255, 200, "\nRemove bloatware? (y/N): ")).lower()
            
            if remove == 'y':
                for category, packages in categories.items():
                    print(rgb(255, 200, 100, f"\n{category} apps:"))
                    for package in packages:
                        print(rgb(255, 200, 150, f"  Removing {package}..."))
                        self.run_command(f"adb shell pm uninstall --user 0 {package}")
        else:
            print(rgb(255, 255, 0, "No bloatware found!"))
    
    def file_transfer_menu(self):
        """File transfer submenu"""
        while True:
            self.print_header()
            print("\n" + rgb(255, 100, 255, "📁 FILE TRANSFER:"))
            print(rgb(100, 200, 255, "-"*40))
            
            options = [
                ("1. Push file to device", (150, 255, 200)),
                ("2. Pull file from device", (200, 255, 150)),
                ("3. List device files (ls)", (150, 200, 255)),
                ("0. Back to Main Menu", (255, 150, 150))
            ]
            
            for text, color in options:
                r, g, b = color
                print(rgb(r, g, b, text))
            
            print(rgb(100, 200, 255, "-"*40))
            
            choice = input("\n" + rgb(255, 255, 255, "Select option: "))
            
            if choice == "1":
                self.push_file()
                self.pause_continue()
            elif choice == "2":
                self.pull_file()
                self.pause_continue()
            elif choice == "3":
                path = input(rgb(255, 255, 255, "Enter device path (default: /sdcard/): ")).strip()
                if not path:
                    path = "/sdcard/"
                self.run_command(f"adb shell ls -la \"{path}\"")
                self.pause_continue()
            elif choice == "0":
                break
            else:
                print(rgb(255, 0, 0, "Invalid option!"))
                time.sleep(1)
    
    def push_file(self):
        """Push file to device"""
        local_file = input(rgb(255, 255, 255, "Enter local file path: ")).strip()
        if not local_file or not os.path.exists(local_file):
            print(rgb(255, 0, 0, "Local file not found!"))
            return
        
        remote_path = input(rgb(255, 255, 255, "Enter device destination path: ")).strip()
        if not remote_path:
            remote_path = "/sdcard/"
        
        print(rgb(255, 255, 100, f"Pushing {local_file} to {remote_path}..."))
        self.run_command(f"adb push \"{local_file}\" \"{remote_path}\"")
    
    def pull_file(self):
        """Pull file from device"""
        remote_file = input(rgb(255, 255, 255, "Enter device file path: ")).strip()
        if not remote_file:
            print(rgb(255, 0, 0, "Please enter a file path!"))
            return
        
        local_path = input(rgb(255, 255, 255, "Enter local destination path: ")).strip()
        if not local_path:
            local_path = "."
        
        print(rgb(255, 255, 100, f"Pulling {remote_file} to {local_path}..."))
        self.run_command(f"adb pull \"{remote_file}\" \"{local_path}\"")
    
    def screenshot_recording_menu(self):
        """Screenshot and recording submenu"""
        while True:
            self.print_header()
            print("\n" + rgb(255, 100, 255, "📸 SCREENSHOT & RECORDING:"))
            print(rgb(100, 200, 255, "-"*40))
            
            options = [
                ("1. Take screenshot", (200, 255, 200)),
                ("2. Start screen recording", (255, 200, 100)),
                ("3. Pull latest screenshot", (150, 200, 255)),
                ("0. Back to Main Menu", (255, 150, 150))
            ]
            
            for text, color in options:
                r, g, b = color
                print(rgb(r, g, b, text))
            
            print(rgb(100, 200, 255, "-"*40))
            
            choice = input("\n" + rgb(255, 255, 255, "Select option: "))
            
            if choice == "1":
                self.take_screenshot()
                self.pause_continue()
            elif choice == "2":
                self.screen_recording()
                self.pause_continue()
            elif choice == "3":
                self.pull_latest_screenshot()
                self.pause_continue()
            elif choice == "0":
                break
            else:
                print(rgb(255, 0, 0, "Invalid option!"))
                time.sleep(1)
    
    def take_screenshot(self):
        """Take device screenshot"""
        filename = input(rgb(255, 255, 255, "Enter screenshot filename (default: screenshot_YYYYMMDD_HHMMSS.png): ")).strip()
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
        
        if not filename.endswith('.png'):
            filename += '.png'
        
        device_path = f"/sdcard/{filename}"
        local_path = filename
        
        print(rgb(255, 255, 100, "Taking screenshot..."))
        self.run_command(f"adb shell screencap -p \"{device_path}\"")
        print(rgb(255, 255, 100, "Pulling screenshot..."))
        self.run_command(f"adb pull \"{device_path}\" \"{local_path}\"")
        print(rgb(0, 255, 0, f"✓ Screenshot saved as: {local_path}"))
    
    def screen_recording(self):
        """Record device screen"""
        print(rgb(255, 255, 100, "Screen Recording Options:"))
        duration = input(rgb(255, 255, 255, "Duration in seconds (default: 10, max: 180): ")).strip()
        if not duration.isdigit():
            duration = "10"
        
        duration = min(int(duration), 180)
        
        filename = input(rgb(255, 255, 255, "Enter video filename (default: recording_YYYYMMDD_HHMMSS.mp4): ")).strip()
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"recording_{timestamp}.mp4"
        
        if not filename.endswith('.mp4'):
            filename += '.mp4'
        
        device_path = f"/sdcard/{filename}"
        
        print(rgb(255, 255, 100, f"Starting screen recording for {duration} seconds..."))
        print(rgb(255, 255, 100, "Press Ctrl+C to stop early"))
        
        try:
            self.run_command(f"adb shell screenrecord --time-limit {duration} \"{device_path}\"")
            time.sleep(2)
            
            print(rgb(255, 255, 100, "Pulling recording..."))
            self.run_command(f"adb pull \"{device_path}\" \"{filename}\"")
            print(rgb(0, 255, 0, f"✓ Recording saved as: {filename}"))
            
        except KeyboardInterrupt:
            print("\n" + rgb(255, 255, 0, "Recording stopped by user."))
            time.sleep(1)
            self.run_command(f"adb pull \"{device_path}\" \"{filename}_partial.mp4\"")
    
    def pull_latest_screenshot(self):
        """Pull the latest screenshot from device"""
        print(rgb(255, 255, 100, "Pulling latest screenshots..."))
        self.run_command("adb pull /sdcard/screenshot_*.png .")
    
    def system_info_menu(self):
        """System information submenu"""
        self.print_header()
        print("\n" + rgb(255, 100, 255, "📊 SYSTEM INFORMATION:"))
        print(rgb(100, 200, 255, "-"*40))
        
        info_commands = [
            ("Device Model", "adb shell getprop ro.product.model"),
            ("Android Version", "adb shell getprop ro.build.version.release"),
            ("Build Number", "adb shell getprop ro.build.display.id"),
            ("Manufacturer", "adb shell getprop ro.product.manufacturer"),
            ("Serial Number", "adb shell getprop ro.serialno"),
            ("Battery Status", "adb shell dumpsys battery"),
            ("Storage Info", "adb shell df -h"),
            ("Memory Info", "adb shell cat /proc/meminfo | head -5")
        ]
        
        for name, cmd in info_commands:
            print("\n" + rgb(100, 255, 100, name + ':'))
            print(rgb(100, 150, 255, "-"*30))
            success, output = self.run_command(cmd, show_output=False)
            if success and output:
                lines = output.strip().split('\n')
                for line in lines[:10]:
                    if ':' in line:
                        key, value = line.split(':', 1)
                        print(rgb(200, 200, 255, key.strip()) + ':' + rgb(255, 255, 200, value.strip()))
                    else:
                        print(rgb(200, 255, 200, line))
            time.sleep(0.1)
        
        self.pause_continue()
    
    def wireless_adb_menu(self):
        """Wireless ADB submenu"""
        while True:
            self.print_header()
            print("\n" + rgb(255, 100, 255, "📡 WIRELESS ADB:"))
            print(rgb(100, 200, 255, "-"*40))
            
            options = [
                ("1. Enable TCP/IP mode (port 5555)", (150, 255, 200)),
                ("2. Connect to device via IP", (200, 255, 150)),
                ("3. Disconnect wireless device", (255, 200, 150)),
                ("4. Show connected devices", (150, 200, 255)),
                ("0. Back to Main Menu", (255, 150, 150))
            ]
            
            for text, color in options:
                r, g, b = color
                print(rgb(r, g, b, text))
            
            print(rgb(100, 200, 255, "-"*40))
            
            choice = input("\n" + rgb(255, 255, 255, "Select option: "))
            
            if choice == "1":
                self.enable_tcpip()
                self.pause_continue()
            elif choice == "2":
                self.connect_wireless()
                self.pause_continue()
            elif choice == "3":
                self.disconnect_wireless()
                self.pause_continue()
            elif choice == "4":
                self.run_command("adb devices")
                self.pause_continue()
            elif choice == "0":
                break
            else:
                print(rgb(255, 0, 0, "Invalid option!"))
                time.sleep(1)
    
    def enable_tcpip(self):
        """Enable TCP/IP mode on device"""
        port = input(rgb(255, 255, 255, "Enter port number (default: 5555): ")).strip()
        if not port:
            port = "5555"
        
        print(rgb(255, 255, 100, f"Enabling TCP/IP mode on port {port}..."))
        self.run_command(f"adb tcpip {port}")
    
    def connect_wireless(self):
        """Connect to device via wireless"""
        ip = input(rgb(255, 255, 255, "Enter device IP address: ")).strip()
        port = input(rgb(255, 255, 255, "Enter port (default: 5555): ")).strip()
        
        if not ip:
            print(rgb(255, 0, 0, "IP address required!"))
            return
        
        if not port:
            port = "5555"
        
        self.wireless_ip = f"{ip}:{port}"
        print(rgb(255, 255, 100, f"Connecting to {self.wireless_ip}..."))
        success, _ = self.run_command(f"adb connect {self.wireless_ip}")
        
        if success:
            self.wireless_mode = True
            self.select_device()
    
    def disconnect_wireless(self):
        """Disconnect wireless device"""
        if self.wireless_ip:
            print(rgb(255, 255, 100, f"Disconnecting {self.wireless_ip}..."))
            self.run_command(f"adb disconnect {self.wireless_ip}")
            self.wireless_mode = False
            self.wireless_ip = None
            self.current_device = None
        else:
            print(rgb(255, 255, 0, "No wireless connection active."))
    
    def logcat_viewer(self):
        """Display logcat output"""
        self.print_header()
        print("\n" + rgb(255, 100, 255, "🪵 LOGCAT VIEWER:"))
        print(rgb(100, 200, 255, "-"*40))
        print(rgb(255, 255, 0, "Press Ctrl+C to stop logcat viewer"))
        print(rgb(100, 200, 255, "-"*40) + "\n")
        
        try:
            self.run_command("adb logcat -v time -b main -b system -b crash", capture=False)
        except KeyboardInterrupt:
            print("\n" + rgb(255, 255, 0, "Logcat viewer stopped."))
        
        self.pause_continue()
    
    def adb_shell(self):
        """Interactive ADB shell"""
        self.print_header()
        print("\n" + rgb(255, 100, 255, "🚀 ADB SHELL:"))
        print(rgb(100, 200, 255, "-"*40))
        print(rgb(255, 255, 0, "Type 'exit' to return to menu"))
        print(rgb(100, 200, 255, "-"*40) + "\n")
        
        try:
            self.run_command("adb shell", capture=False)
        except KeyboardInterrupt:
            print("\n" + rgb(255, 255, 0, "Shell exited."))
        
        self.pause_continue()
    
    def pause_continue(self):
        """Ask user to continue or return to home"""
        print("\n" + rgb(100, 200, 255, "="*60))
        choice = input(rgb(255, 255, 255, "[Enter] Continue | [H] Home Menu | [Q] Quit: ")).strip().lower()
        
        if choice == 'h':
            return 'home'
        elif choice == 'q':
            self.is_running = False
            return 'quit'
        return 'continue'
    
    def run(self):
        """Main program loop"""
        self.select_device()
        
        while self.is_running:
            self.show_main_menu()
            
            choice = input("\n" + rgb(255, 255, 255, "Select menu option (0-13): ")).strip()
            
            if choice == "1":
                self.device_management_menu()
            elif choice == "2":
                self.reboot_menu()
            elif choice == "3":
                self.package_management_menu()
            elif choice == "4":
                self.install_apk_menu()
            elif choice == "5":
                self.file_transfer_menu()
            elif choice == "6":
                self.screenshot_recording_menu()
            elif choice == "7":
                self.system_info_menu()
            elif choice == "8":
                self.wireless_adb_menu()
            elif choice == "9":
                self.logcat_viewer()
            elif choice == "10":
                self.adb_shell()
            elif choice == "11":
                self.select_device()
            elif choice == "0":
                print("\n" + rgb(0, 255, 0, "Thank you for using ADB Management Tool!"))
                print(rgb(0, 200, 255, "Goodbye! 👋"))
                self.is_running = False
                break
            else:
                print(rgb(255, 0, 0, "Invalid option! Please try again."))
                time.sleep(1)
        
        if self.wireless_mode and self.wireless_ip:
            self.run_command(f"adb disconnect {self.wireless_ip}")


def main():
    """Main entry point"""
    print(rgb(0, 200, 255, "\nInitializing ADB Management Tool..."))
    
    try:
        manager = ADBManager()
        manager.run()
    except KeyboardInterrupt:
        print("\n" + rgb(255, 255, 0, "\nProgram interrupted by user."))
    except Exception as e:
        print("\n" + rgb(255, 0, 0, f"\nAn error occurred: {str(e)}"))
        print(rgb(255, 255, 0, "Please ensure ADB is properly configured."))
    finally:
        print("\n" + rgb(0, 200, 255, "ADB Tool terminated."))
        sys.exit(0)


if __name__ == "__main__":
    main()