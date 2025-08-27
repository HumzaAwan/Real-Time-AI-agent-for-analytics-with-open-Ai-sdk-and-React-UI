# 📚 IMPORTS ANALYSIS - FASTER WHISPER SYSTEM

This document provides a comprehensive breakdown of all import statements used across the entire Faster Whisper system.

## 🏗️ SYSTEM COMPONENTS AND THEIR IMPORTS

### **1. 🎤 STT Server (`stt_server.py`)**
**Purpose**: Main speech-to-text server with real-time workflow tracking

```python
# System and Standard Library
import os
import threading
import time
import warnings
import requests
import json

# Web Framework and Extensions
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit

# Audio Processing
import pyaudio
import numpy as np
import librosa
import whisper
```

**Key Dependencies**: Flask, SocketIO, PyAudio, Whisper, NumPy, Librosa

---

### **2. 📊 CSV Analytics Server (`csv_ana_server.py`)**
**Purpose**: Data analytics and chart generation server

```python
# Data Processing and Visualization
import requests
import matplotlib
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patheffects as path_effects
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib import cm

# Date and Time
from datetime import datetime, timedelta

# System and Utilities
import json
import os
import re
import warnings
import threading
import queue
import uuid

# Web Framework
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit
```

**Key Dependencies**: Flask, SocketIO, Pandas, Matplotlib, NumPy, Requests

---

### **3. 🤖 LLM Server (`server_side.py`)**
**Purpose**: Language model server with tool calling and date parsing

```python
# AI and Language Models
import openai
from openai import OpenAI

# Web Framework
from flask import Flask, request, Response, jsonify

# System and Utilities
import time
import json
import re
from datetime import datetime, timedelta
```

**Key Dependencies**: Flask, OpenAI, Standard library modules

---

### **4. 🎨 React Frontend (`src/`)**
**Purpose**: Modern web interface with real-time updates

```javascript
// Core React
import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

// Icons and UI
import { 
  Mic, Brain, FileText, Bot, Wrench, 
  BarChart3, Monitor, CheckCircle, Clock,
  Wifi, WifiOff, Server, CheckCircle, XCircle
} from 'lucide-react'

// Services
import STTClientService from './services/sttClient'
import { io } from 'socket.io-client'
```

**Key Dependencies**: React, Framer Motion, Lucide React, Socket.IO Client

---

### **5. 🚀 System Startup Script (`start_system.py`)**
**Purpose**: Automated server startup and management

```python
# System and Process Management
import subprocess
import time
import sys
import os
from pathlib import Path
```

**Key Dependencies**: Standard library modules only

---

### **6. 📱 Additional Scripts**

#### **Menu Mic Transcriber (`menu_mic_transcriber.py`)**
```python
import os
import argparse
import pyaudio
import numpy as np
import librosa
import whisper
import threading
import time
import warnings
```

#### **Simple Mic Transcriber (`simple_mic_transcriber.py`)**
```python
import os
import argparse
import pyaudio
import wave
import numpy as np
import librosa
import whisper
import tempfile
import threading
import keyboard
import time
```

#### **Mic Transcriber (`mic_transcriber.py`)**
```python
import os
import argparse
import asyncio
import pyaudio
import wave
import threading
import time
import tempfile
from faster_whisper import WhisperModel
import numpy as np
import librosa
```

#### **STT Client (`stt_client.py`)**
```python
import requests
import json
import time
import argparse
```

---

## 🔍 IMPORT CATEGORIES

### **🌐 Web Framework & Communication**
- **Flask**: Web server framework
- **Flask-CORS**: Cross-origin resource sharing
- **Flask-SocketIO**: WebSocket support for real-time updates
- **Socket.IO Client**: Frontend WebSocket client

### **🎤 Audio Processing**
- **PyAudio**: Audio input/output
- **Librosa**: Audio analysis and processing
- **Whisper**: Speech recognition
- **Faster-Whisper**: Optimized Whisper implementation
- **Wave**: WAV file handling

### **📊 Data Processing & Visualization**
- **NumPy**: Numerical computing
- **Pandas**: Data manipulation and analysis
- **Matplotlib**: Chart generation and plotting
- **Seaborn**: Statistical data visualization

### **🤖 AI & Language Models**
- **OpenAI**: API client for language models
- **Ollama**: Local LLM integration

### **🔧 System & Utilities**
- **Standard Library**: os, sys, time, threading, json, re, etc.
- **Requests**: HTTP client library
- **Python-dotenv**: Environment variable management

---

## 📋 INSTALLATION COMMANDS

### **Core Dependencies:**
```bash
pip install flask flask-cors flask-socketio python-socketio
pip install pyaudio librosa openai-whisper faster-whisper
pip install numpy pandas matplotlib seaborn
pip install requests openai python-dotenv
```

### **Frontend Dependencies:**
```bash
npm install react react-dom framer-motion lucide-react socket.io-client
npm install -D vite @vitejs/plugin-react tailwindcss autoprefixer
```

---

## ⚠️ IMPORTANT NOTES

### **Built-in Libraries (No Installation Needed):**
- `os`, `sys`, `time`, `threading`, `subprocess`, `pathlib`
- `json`, `re`, `warnings`, `tempfile`, `uuid`
- `datetime`, `timedelta`, `asyncio`, `queue`
- `argparse`, `keyboard`

### **System Dependencies:**
- **PyAudio**: May require system audio libraries
- **Whisper**: Requires sufficient RAM for model loading
- **Matplotlib**: May require system graphics libraries

### **Version Compatibility:**
- All versions specified in `requirements.txt` are tested and compatible
- Python 3.8+ recommended for optimal performance
- Node.js 16+ required for frontend development

---

## 🚀 QUICK INSTALLATION

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Install Node.js dependencies
npm install

# 3. Start the system
python start_system.py
```

This comprehensive import analysis ensures all dependencies are properly documented and installable! 🎯
