# 🚀 Faster Whisper - Real-Time Speech-to-Text Analytics System

A comprehensive, real-time speech-to-text analytics system with interactive workflow visualization, powered by OpenAI Whisper, LLM processing, and real-time data visualization.

## 🏗️ System Architecture

### **Multi-Server Architecture**
The system consists of **4 main components** working together:

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Client  │    │   STT Server     │    │ CSV Analytics   │    │   LLM Server    │
│   (Frontend)    │◄──►│   (Port 5002)    │◄──►│   Server        │◄──►│   (Port 5000)   │
│                 │    │                  │    │   (Port 5001)   │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📁 Component Breakdown

### **1. 🎨 React Frontend (`src/`)**
- **Technology**: React 18 + Vite + Tailwind CSS
- **Port**: 3000 (development)
- **Features**:
  - Real-time audio recording interface
  - Interactive workflow visualization
  - Live transcription display
  - Analytics results with chart visualization
  - WebSocket-based real-time updates

### **2. 🎤 STT Server (`stt_server.py`)**
- **Technology**: Python Flask + SocketIO + PyAudio + Whisper
- **Port**: 5002
- **Features**:
  - Real-time audio recording and processing
  - OpenAI Whisper speech-to-text conversion
  - WebSocket workflow status broadcasting
  - Audio preprocessing and optimization
  - Multi-device audio input support

### **3. 📊 CSV Analytics Server (`csv_ana_server.py`)**
- **Technology**: Python Flask + SocketIO + Pandas + Matplotlib
- **Port**: 5001
- **Features**:
  - Trip data analytics and visualization
  - Chart generation (bar charts, heatmaps, performance metrics)
  - LLM-powered query processing
  - Real-time workflow status updates
  - Chart serving and management

### **4. 🤖 LLM Server (`server_side.py`)**
- **Technology**: Python Flask + OpenAI API + Ollama
- **Port**: 5000
- **Features**:
  - Natural language date parsing
  - Tool selection and execution
  - Enhanced query understanding
  - Date range extraction and validation
  - Trip analytics tool orchestration

## 🔄 Data Flow Architecture

### **Complete Workflow:**
```
🎤 Audio Input → 🎯 STT Processing → 📝 Transcription → 🤖 LLM Analysis → 🔧 Tool Execution → 📊 Chart Generation → 🖼️ Display
```

### **Real-Time Communication:**
- **WebSocket (Socket.IO)**: Live workflow progression updates
- **HTTP REST API**: Data transfer (transcriptions, analytics, charts)
- **Hybrid Approach**: Real-time UX + reliable data delivery

## 🚀 Quick Start

### **Prerequisites:**
- Python 3.8+
- Node.js 16+
- Audio input device (microphone)
- Ollama running locally (for LLM server)

### **1. Install Python Dependencies:**
```bash
pip install -r requirements.txt
```

### **2. Install Frontend Dependencies:**
```bash
npm install
```

### **3. Start All Servers:**

#### **Terminal 1 - LLM Server:**
```bash
python server_side.py
# Server runs on http://localhost:5000
```

#### **Terminal 2 - CSV Analytics Server:**
```bash
python csv_ana_server.py
# Server runs on http://localhost:5001
```

#### **Terminal 3 - STT Server:**
```bash
python stt_server.py
# Server runs on http://localhost:5002
```

#### **Terminal 4 - Frontend:**
```bash
npm run dev
# App runs on http://localhost:3000
```

## 🔧 Configuration

### **Environment Variables:**
```bash
# LLM Server
OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_API_KEY=ollama

# STT Server
WHISPER_MODEL_SIZE=medium
AUDIO_DEVICE_INDEX=0
LANGUAGE=en

# CSV Analytics Server
CSV_FILE_PATH=Generated_Trip_Data.csv
LLM_SERVER_URL=http://localhost:5000/chat
```

### **Port Configuration:**
- **Frontend**: 3000
- **LLM Server**: 5000
- **CSV Analytics**: 5001
- **STT Server**: 5002

## 📊 Features

### **🎤 Audio Processing:**
- Real-time microphone input
- High-quality audio preprocessing
- Whisper model optimization
- Multi-format audio support

### **🤖 AI-Powered Analytics:**
- Natural language query understanding
- Intelligent tool selection
- Date range parsing and validation
- Dynamic chart generation

### **📈 Data Visualization:**
- Interactive charts and graphs
- Performance benchmarking
- Trip analytics and metrics
- Real-time data updates

### **🔄 Workflow Management:**
- Live progress tracking
- Real-time status updates
- Interactive workflow visualization
- Error handling and recovery

## 🛠️ Development

### **Project Structure:**
```
Faster whisper/
├── src/                    # React frontend
│   ├── components/        # UI components
│   ├── services/          # API services
│   └── App.jsx           # Main application
├── stt_server.py          # Speech-to-text server
├── csv_ana_server.py      # Analytics server
├── server_side.py         # LLM server
├── requirements.txt        # Python dependencies
├── package.json           # Node.js dependencies
└── README.md              # This file
```

### **Key Technologies:**
- **Frontend**: React, Vite, Tailwind CSS, Framer Motion, Socket.IO Client
- **Backend**: Flask, SocketIO, PyAudio, Whisper, Pandas, Matplotlib
- **AI/ML**: OpenAI Whisper, Ollama LLM, Natural Language Processing
- **Real-time**: WebSocket, Socket.IO, Live workflow updates

## 🔍 API Endpoints

### **STT Server (`:5002`):**
- `GET /health` - Server health check
- `GET /status` - Recording status
- `GET /workflow_status` - Current workflow stage
- `POST /start_recording` - Start audio recording
- `POST /stop_recording` - Stop and process audio

### **CSV Analytics Server (`:5001`):**
- `GET /health` - Server health check
- `GET /status` - Analytics status
- `POST /process_query` - Process analytics query
- `GET /chart/<filename>` - Serve chart images
- `GET /charts` - List available charts

### **LLM Server (`:5000`):**
- `GET /health` - Server health check
- `POST /chat` - Process LLM requests with tool calling

## 🚨 Troubleshooting

### **Common Issues:**

#### **Audio Not Working:**
- Check microphone permissions
- Verify audio device selection
- Ensure PyAudio is properly installed

#### **WebSocket Connection Issues:**
- Verify all servers are running
- Check port configurations
- Ensure firewall allows connections

#### **Chart Generation Fails:**
- Check CSV data file exists
- Verify LLM server connectivity
- Check matplotlib backend configuration

### **Debug Mode:**
Enable debug logging in each server by setting `debug=True` in Flask configurations.

## 🔮 Future Enhancements

- **Multi-language Support**: Additional language models
- **Cloud Deployment**: Docker containerization
- **Advanced Analytics**: Machine learning insights
- **Mobile App**: React Native companion app
- **API Integration**: Third-party data sources

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review server logs for error messages
- Ensure all dependencies are properly installed
- Verify network connectivity between services

---

**Built with ❤️ using modern web technologies and AI/ML frameworks**
