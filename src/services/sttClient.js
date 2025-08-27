import { io } from 'socket.io-client';

/**
 * STT Client Service
 * Handles all communication with the STT server
 */

class STTClientService {
  constructor(sttServerUrl = "http://localhost:5002") {
    this.sttServerUrl = sttServerUrl.replace(/\/$/, '');
    this.isConnected = false;
    this.socket = null;
    this.csvSocket = null;
    this.workflowCallbacks = [];
  }

  /**
   * Check if STT server is healthy
   */
  async checkHealth() {
    try {
      const response = await fetch(`${this.sttServerUrl}/health`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (response.ok) {
        const data = await response.json();
        this.isConnected = true;
        return {
          success: true,
          data: data,
          message: 'Server is healthy and ready!'
        };
      } else {
        this.isConnected = false;
        return {
          success: false,
          message: `Server unhealthy: ${response.status}`
        };
      }
    } catch (error) {
      this.isConnected = false;
      return {
        success: false,
        message: `Cannot connect to server: ${error.message}`
      };
    }
  }

  /**
   * Get STT server status
   */
  async getStatus() {
    try {
      const response = await fetch(`${this.sttServerUrl}/status`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          data: data
        };
      } else {
        return {
          success: false,
          message: `Failed to get status: ${response.status}`
        };
      }
    } catch (error) {
      return {
        success: false,
        message: `Error getting status: ${error.message}`
      };
    }
  }

  /**
   * Start recording on STT server
   */
  async startRecording() {
    try {
      const response = await fetch(`${this.sttServerUrl}/start_recording`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          data: data,
          message: 'Recording started successfully!'
        };
      } else {
        const errorData = await response.json();
        return {
          success: false,
          message: `Failed to start recording: ${errorData.error || 'Unknown error'}`
        };
      }
    } catch (error) {
      return {
        success: false,
        message: `Error starting recording: ${error.message}`
      };
    }
  }

  /**
   * Stop recording and get transcription + analytics
   */
  async stopRecording() {
    try {
      const response = await fetch(`${this.sttServerUrl}/stop_recording`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (response.ok) {
        const data = await response.json();
        
        // Validate and sanitize the data to prevent crashes
        const sanitizedData = this.sanitizeAnalyticsData(data);
        
        return {
          success: true,
          data: sanitizedData,
          message: 'Recording stopped and processed!'
        };
      } else {
        const errorData = await response.json();
        return {
          success: false,
          message: `Failed to stop recording: ${errorData.error || 'Unknown error'}`
        };
      }
    } catch (error) {
      return {
        success: false,
        message: `Error stopping recording: ${error.message}`
      };
    }
  }

  /**
   * Sanitize analytics data to prevent frontend crashes
   */
  sanitizeAnalyticsData(data) {
    try {
      const sanitized = { ...data };
      
      // Ensure transcription is a string and not too long
      if (sanitized.transcription && typeof sanitized.transcription === 'string') {
        if (sanitized.transcription.length > 10000) {
          sanitized.transcription = sanitized.transcription.substring(0, 10000) + '... [truncated]';
        }
      }
      
      // Sanitize analytics response to prevent crashes
      if (sanitized.analytics_response) {
        const analytics = sanitized.analytics_response;
        
        // Limit response size to prevent memory issues
        if (analytics.response && typeof analytics.response === 'string') {
          if (analytics.response.length > 50000) {
            analytics.response = analytics.response.substring(0, 50000) + '\n\n... [response truncated due to size]';
          }
        }
        
        // Ensure error is a string
        if (analytics.error && typeof analytics.error !== 'string') {
          analytics.error = String(analytics.error);
        }
      }
      
      return sanitized;
    } catch (error) {
      console.error('Error sanitizing data:', error);
      // Return safe fallback data
      return {
        transcription: data.transcription || 'Transcription processing error',
        analytics_response: {
          error: 'Data processing error occurred'
        }
      };
    }
  }

  /**
   * Quick recording session
   */
  async quickRecord(duration = 5) {
    try {
      // Start recording
      const startResult = await this.startRecording();
      if (!startResult.success) {
        return startResult;
      }

      // Wait for specified duration
      await new Promise(resolve => setTimeout(resolve, duration * 1000));

      // Stop recording
      const stopResult = await this.stopRecording();
      return stopResult;
    } catch (error) {
      return {
        success: false,
        message: `Quick recording error: ${error.message}`
      };
    }
  }

  /**
   * Connect to Socket.IO for real-time workflow updates
   */
  connectWebSocket() {
    try {
      // Connect to STT server Socket.IO
      this.socket = io(this.sttServerUrl, {
        transports: ['websocket', 'polling'],
        timeout: 20000
      });
      
      this.socket.on('connect', () => {
        console.log('🔌 Connected to STT server Socket.IO');
        this.isConnected = true;
      });
      
      this.socket.on('workflow_update', (data) => {
        console.log('STT Workflow update received:', data);
        this.notifyWorkflowUpdate(data);
      });
      
      this.socket.on('disconnect', () => {
        console.log('STT Socket.IO connection disconnected');
        this.isConnected = false;
      });
      
      this.socket.on('connect_error', (error) => {
        console.error('STT Socket.IO connection error:', error);
        this.isConnected = false;
      });
      
      // Connect to CSV Analytics server Socket.IO
      this.csvSocket = io('http://localhost:5001', {
        transports: ['websocket', 'polling'],
        timeout: 20000
      });
      
      this.csvSocket.on('connect', () => {
        console.log('🔌 Connected to CSV Analytics Socket.IO');
      });
      
      this.csvSocket.on('csv_workflow_update', (data) => {
        console.log('CSV Workflow update received:', data);
        this.notifyWorkflowUpdate(data);
      });
      
      this.csvSocket.on('disconnect', () => {
        console.log('CSV Socket.IO connection disconnected');
      });
      
      this.csvSocket.on('connect_error', (error) => {
        console.error('CSV Socket.IO connection error:', error);
      });
      
    } catch (error) {
      console.error('Failed to connect Socket.IO:', error);
    }
  }
  
  /**
   * Disconnect Socket.IO
   */
  disconnectWebSocket() {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
    }
    if (this.csvSocket) {
      this.csvSocket.disconnect();
      this.csvSocket = null;
    }
  }
  
  /**
   * Add workflow update callback
   */
  onWorkflowUpdate(callback) {
    this.workflowCallbacks.push(callback);
  }
  
  /**
   * Notify workflow update callbacks
   */
  notifyWorkflowUpdate(data) {
    this.workflowCallbacks.forEach(callback => {
      try {
        callback(data);
      } catch (error) {
        console.error('Workflow callback error:', error);
      }
    });
  }
  
  /**
   * Get current workflow status
   */
  async getWorkflowStatus() {
    try {
      const response = await fetch(`${this.sttServerUrl}/workflow_status`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          data: data
        };
      } else {
        return {
          success: false,
          message: `Failed to get workflow status: ${response.status}`
        };
      }
    } catch (error) {
      return {
        success: false,
        message: `Error getting workflow status: ${error.message}`
      };
    }
  }

  /**
   * Test connection to server
   */
  async testConnection() {
    return await this.checkHealth();
  }
}

export default STTClientService;
