#!/usr/bin/env python3
"""
🚀 Faster Whisper System Startup Script
Launches all servers in the correct order with proper error handling
"""

import subprocess
import time
import sys
import os
from pathlib import Path

def print_banner():
    """Print the system banner"""
    print("=" * 80)
    print("🚀 FASTER WHISPER - REAL-TIME SPEECH-TO-TEXT ANALYTICS SYSTEM")
    print("=" * 80)
    print("🎯 Starting all system components...")
    print("=" * 80)

def check_dependencies():
    """Check if required Python packages are installed"""
    required_packages = [
        'flask', 'flask_cors', 'flask_socketio', 'pyaudio', 
        'librosa', 'whisper', 'numpy', 'pandas', 'matplotlib'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing required packages: {', '.join(missing_packages)}")
        print("💡 Install them with: pip install -r requirements.txt")
        return False
    
    print("✅ All required packages are installed")
    return True

def start_server(name, script_path, port, delay=2):
    """Start a server process"""
    try:
        print(f"🚀 Starting {name} on port {port}...")
        
        # Check if script exists
        if not os.path.exists(script_path):
            print(f"❌ {name} script not found: {script_path}")
            return None
        
        # Start the server process
        process = subprocess.Popen([
            sys.executable, script_path
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Wait for server to start
        time.sleep(delay)
        
        # Check if process is still running
        if process.poll() is None:
            print(f"✅ {name} started successfully on port {port}")
            return process
        else:
            stdout, stderr = process.communicate()
            print(f"❌ {name} failed to start:")
            print(f"   STDOUT: {stdout}")
            print(f"   STDERR: {stderr}")
            return None
            
    except Exception as e:
        print(f"❌ Error starting {name}: {e}")
        return None

def main():
    """Main startup function"""
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Define servers to start
    servers = [
        {
            'name': 'LLM Server',
            'script': 'server_side.py',
            'port': 5000,
            'delay': 3
        },
        {
            'name': 'CSV Analytics Server',
            'script': 'csv_ana_server.py',
            'port': 5001,
            'delay': 3
        },
        {
            'name': 'STT Server',
            'script': 'stt_server.py',
            'port': 5002,
            'delay': 3
        }
    ]
    
    # Start servers
    processes = []
    for server in servers:
        process = start_server(
            server['name'], 
            server['script'], 
            server['port'], 
            server['delay']
        )
        
        if process:
            processes.append((server['name'], process))
        else:
            print(f"❌ Failed to start {server['name']}, stopping startup")
            # Stop any running processes
            for name, proc in processes:
                print(f"🛑 Stopping {name}...")
                proc.terminate()
            sys.exit(1)
    
    print("\n" + "=" * 80)
    print("🎉 ALL SERVERS STARTED SUCCESSFULLY!")
    print("=" * 80)
    print("📱 Next steps:")
    print("   1. Open a new terminal and run: npm run dev")
    print("   2. Open your browser to: http://localhost:3000")
    print("   3. Connect to the STT server at: http://localhost:5002")
    print("=" * 80)
    print("🛑 Press Ctrl+C to stop all servers")
    print("=" * 80)
    
    try:
        # Keep the script running and monitor processes
        while True:
            time.sleep(1)
            
            # Check if any process has died
            for name, process in processes:
                if process.poll() is not None:
                    print(f"❌ {name} has stopped unexpectedly")
                    # Stop all other processes
                    for other_name, other_proc in processes:
                        if other_proc != process:
                            print(f"🛑 Stopping {other_name}...")
                            other_proc.terminate()
                    sys.exit(1)
                    
    except KeyboardInterrupt:
        print("\n🛑 Shutting down all servers...")
        
        # Stop all processes
        for name, process in processes:
            print(f"🛑 Stopping {name}...")
            process.terminate()
            process.wait()
        
        print("✅ All servers stopped")
        sys.exit(0)

if __name__ == "__main__":
    main()
