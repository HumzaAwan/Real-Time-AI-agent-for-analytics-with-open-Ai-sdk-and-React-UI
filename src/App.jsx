import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import STTClientService from './services/sttClient';
import Header from './components/Header';
import ConnectionPanel from './components/ConnectionPanel';
import RecordingControls from './components/RecordingControls';
import QuickRecordPanel from './components/QuickRecordPanel';
import StatusPanel from './components/StatusPanel';
import TranscriptionDisplay from './components/TranscriptionDisplay';
import AnalyticsDisplay from './components/AnalyticsDisplay';
import ChartDisplay from './components/ChartDisplay';
import WorkflowDisplay from './components/WorkflowDisplay';

function App() {
  const [sttClient, setSttClient] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [serverUrl, setServerUrl] = useState('http://localhost:5002');
  const [status, setStatus] = useState({});
  const [transcription, setTranscription] = useState('');
  const [analytics, setAnalytics] = useState(null);
  const [logs, setLogs] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isProcessingAnalytics, setIsProcessingAnalytics] = useState(false);
  const [workflowStage, setWorkflowStage] = useState(null);

  // Initialize STT client
  const initializeClient = (url) => {
    const client = new STTClientService(url);
    
    // Set up real-time workflow updates
    client.onWorkflowUpdate((data) => {
      console.log('Real-time workflow update received:', data);
      if (data.stage) {
        console.log('Updating workflow stage to:', data.stage);
        updateWorkflowStage(data.stage);
      }
    });
    
    // Connect to WebSocket for real-time updates
    client.connectWebSocket();
    
    // Get initial workflow status
    setTimeout(async () => {
      try {
        const statusResult = await client.getWorkflowStatus();
        if (statusResult.success && statusResult.data.current_stage) {
          console.log('Initial workflow status:', statusResult.data);
          updateWorkflowStage(statusResult.data.current_stage);
        }
      } catch (error) {
        console.log('Could not get initial workflow status:', error);
      }
    }, 1000);
    
    setSttClient(client);
    return client;
  };

  // Connect to server
  const connectToServer = async (url) => {
    setIsLoading(true);
    const client = initializeClient(url);
    
    try {
      const result = await client.testConnection();
      if (result.success) {
        setIsConnected(true);
        setServerUrl(url);
        addLog('success', `Connected to ${url}`);
        
        // Get initial status
        const statusResult = await client.getStatus();
        if (statusResult.success) {
          setStatus(statusResult.data);
        }
      } else {
        setIsConnected(false);
        addLog('error', result.message);
      }
    } catch (error) {
      setIsConnected(false);
      addLog('error', `Connection failed: ${error.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  // Add log entry
  const addLog = (type, message) => {
    try {
      const timestamp = new Date().toLocaleTimeString();
      const newLog = { id: Date.now(), type, message, timestamp };
      setLogs(prev => [newLog, ...prev.slice(0, 49)]); // Keep last 50 logs
    } catch (error) {
      console.error('Failed to add log:', error);
    }
  };

  // Update workflow stage
  const updateWorkflowStage = (stage) => {
    setWorkflowStage(stage);
    console.log('Workflow stage updated to:', stage);
  };

  // Memory cleanup function
  const cleanupMemory = () => {
    try {
      // Clear old logs if too many
      setLogs(prev => prev.slice(0, 25)); // Keep only last 25 logs
      
      // Clear analytics if too large
      setAnalytics(prev => {
        if (prev && prev.response && prev.response.length > 100000) {
          return { ...prev, response: prev.response.substring(0, 50000) + '\n\n... [truncated for memory]' };
        }
        return prev;
      });
    } catch (error) {
      console.error('Memory cleanup error:', error);
    }
  };

  // Periodic memory cleanup
  useEffect(() => {
    const interval = setInterval(cleanupMemory, 30000); // Every 30 seconds
    return () => clearInterval(interval);
  }, []);

  // Cleanup WebSocket connections on unmount
  useEffect(() => {
    return () => {
      if (sttClient) {
        sttClient.disconnectWebSocket();
      }
    };
  }, [sttClient]);

  // Auto-scroll to chart when analytics are received
  useEffect(() => {
    if (analytics) {
      console.log('Analytics data received for chart display:', analytics);
      
      // Small delay to ensure the chart component is rendered
      const timer = setTimeout(() => {
        const chartElement = document.getElementById('chart-display');
        if (chartElement) {
          chartElement.scrollIntoView({ 
            behavior: 'smooth', 
            block: 'start',
            inline: 'nearest'
          });
          addLog('info', 'Scrolled to chart display');
        }
      }, 300); // 300ms delay to ensure rendering is complete
      
      return () => clearTimeout(timer);
    }
  }, [analytics]);

  // Start recording
  const startRecording = async () => {
    if (!sttClient || !isConnected) return;
    
    setIsLoading(true);
    setWorkflowStage(null); // Reset workflow first
    setTranscription('');
    setAnalytics(null);
    
    try {
      const result = await sttClient.startRecording();
      if (result.success) {
        setIsRecording(true);
        addLog('success', 'Recording started');
        // Workflow stages will be updated via WebSocket in real-time
      } else {
        addLog('error', result.message);
        setWorkflowStage(null); // Reset workflow on error
      }
    } catch (error) {
      addLog('error', `Failed to start recording: ${error.message}`);
      setWorkflowStage(null); // Reset workflow on error
    } finally {
      setIsLoading(false);
    }
  };

  // Stop recording
  const stopRecording = async () => {
    if (!sttClient || !isRecording) return;
    
    setIsLoading(true);
    try {
      const result = await sttClient.stopRecording();
      if (result.success) {
        setIsRecording(false);
        
        // Safely set transcription with error handling
        try {
          const transcription = result.data.transcription || '';
          setTranscription(transcription);
          addLog('success', `Recording stopped. Transcription: ${transcription.substring(0, 100)}${transcription.length > 100 ? '...' : ''}`);
        } catch (error) {
          setTranscription('Transcription processing error');
          addLog('error', 'Failed to process transcription');
        }
        
        // Safely set analytics with error handling
        try {
          const analytics = result.data.analytics_response || null;
          console.log('Raw analytics data:', analytics); // Debug log
          console.log('Analytics response type:', typeof analytics?.response);
          console.log('Analytics response content:', analytics?.response);
          
          if (analytics && (analytics.response || analytics.error)) {
            // Validate analytics structure - handle nested response objects
            const validatedAnalytics = {
              response: analytics.response || null,
              error: analytics.error || null
            };
            
            console.log('Validated analytics:', validatedAnalytics); // Debug log
            
            // Only set if we have valid data (response can be object or string)
            if (validatedAnalytics.response || validatedAnalytics.error) {
              // Set processing state to show loading
              setIsProcessingAnalytics(true);
              
              // Process analytics in a timeout to prevent blocking
              setTimeout(() => {
                try {
                  setAnalytics(validatedAnalytics);
                  addLog('success', 'Analytics data received');
                  // Workflow stages will be updated via WebSocket in real-time
                } catch (error) {
                  console.error('Error setting analytics:', error);
                  setAnalytics({ error: 'Analytics display error' });
                  addLog('error', 'Failed to display analytics data');
                } finally {
                  setIsProcessingAnalytics(false);
                }
              }, 100);
            } else {
              setAnalytics(null);
              addLog('info', 'No valid analytics data received');
            }
          } else {
            setAnalytics(null);
            addLog('info', 'No analytics data received');
          }
        } catch (error) {
          console.error('Analytics processing error:', error); // Debug log
          setAnalytics({ error: 'Analytics processing error' });
          addLog('error', 'Failed to process analytics data');
        }
        
      } else {
        addLog('error', result.message);
      }
    } catch (error) {
      addLog('error', `Failed to stop recording: ${error.message}`);
      // Reset states on error
      setIsRecording(false);
      setTranscription('');
      setAnalytics(null);
    } finally {
      setIsLoading(false);
    }
  };

  // Quick record
  const quickRecord = async (duration) => {
    if (!sttClient || !isConnected) return;
    
    setIsLoading(true);
    setWorkflowStage(null); // Reset workflow
    setTranscription('');
    setAnalytics(null);
    
    updateWorkflowStage('recording'); // Start workflow
    try {
      const result = await sttClient.quickRecord(duration);
      if (result.success) {
        setTranscription(result.data.transcription || '');
        setAnalytics(result.data.analytics_response || null);
        
        // Workflow stages will be updated via WebSocket in real-time
        
        addLog('success', `Quick recording completed (${duration}s)`);
      } else {
        addLog('error', result.message);
        setWorkflowStage(null); // Reset workflow on error
      }
    } catch (error) {
      addLog('error', `Quick recording failed: ${error.message}`);
      setWorkflowStage(null); // Reset workflow on error
    } finally {
      setIsLoading(false);
    }
  };

  // Check server health
  const checkHealth = async () => {
    if (!sttClient) return;
    
    try {
      const result = await sttClient.checkHealth();
      if (result.success) {
        addLog('success', result.message);
      } else {
        addLog('error', result.message);
      }
    } catch (error) {
      addLog('error', `Health check failed: ${error.message}`);
    }
  };

  // Get server status
  const getStatus = async () => {
    if (!sttClient) return;
    
    try {
      const result = await sttClient.getStatus();
      if (result.success) {
        setStatus(result.data);
        addLog('success', 'Status retrieved successfully');
      } else {
        addLog('error', result.message);
      }
    } catch (error) {
      addLog('error', `Status check failed: ${error.message}`);
    }
  };

  return (
    <div className="min-h-screen section-bg">
      <div className="container mx-auto px-4 py-8">
        <Header />
        
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mt-8">
          {/* Left Column - Connection & Controls */}
          <div className="space-y-6">
            <ConnectionPanel 
              serverUrl={serverUrl}
              isConnected={isConnected}
              isLoading={isLoading}
              onConnect={connectToServer}
            />
            
            <RecordingControls 
              isConnected={isConnected}
              isRecording={isRecording}
              isLoading={isLoading}
              onStartRecording={startRecording}
              onStopRecording={stopRecording}
              onCheckHealth={checkHealth}
              onGetStatus={getStatus}
            />
            
            <QuickRecordPanel 
              isConnected={isConnected}
              isLoading={isLoading}
              onQuickRecord={quickRecord}
            />
          </div>

          {/* Center Column - Status & Transcription */}
          <div className="space-y-6">
            <StatusPanel status={status} />
            
            <TranscriptionDisplay 
              transcription={transcription}
              isRecording={isRecording}
            />
            
            {isProcessingAnalytics && (
              <motion.div 
                className="card text-center py-8"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ duration: 0.3 }}
              >
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
                <p className="text-gray-300 font-medium">Processing Analytics...</p>
                <p className="text-sm text-gray-500 mt-1">This may take a moment for large responses</p>
              </motion.div>
            )}
            {analytics && (analytics.response || analytics.error) && (
              <>
                <AnalyticsDisplay analytics={analytics} />
              </>
            )}
          </div>

          {/* Right Column - Workflow & Logs */}
          <div className="space-y-6">
            {/* Workflow Display */}
            <WorkflowDisplay 
              currentStage={workflowStage}
              isRecording={isRecording}
              isProcessingAnalytics={isProcessingAnalytics}
              isConnected={isConnected}
            />
            
            {/* Activity Log */}
            <motion.div 
              className="card"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.3 }}
            >
              <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                <span className="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
                Activity Log
              </h3>
              <div className="max-h-64 overflow-y-auto space-y-2">
                <AnimatePresence>
                  {logs.map((log) => (
                    <motion.div
                      key={log.id}
                      initial={{ opacity: 0, y: -10 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: 10 }}
                      className={`text-sm p-2 rounded-lg ${
                        log.type === 'success' 
                          ? 'bg-green-50 text-green-700 border border-green-200'
                          : log.type === 'error'
                          ? 'bg-red-50 text-red-700 border border-red-200'
                          : 'bg-blue-50 text-blue-700 border border-blue-200'
                      }`}
                    >
                      <span className="text-xs text-gray-500">{log.timestamp}</span>
                      <div className="mt-1">{log.message}</div>
                    </motion.div>
                  ))}
                </AnimatePresence>
                {logs.length === 0 && (
                  <div className="text-gray-400 text-center py-8">
                    No activity yet
                  </div>
                )}
              </div>
            </motion.div>
          </div>
        </div>

        {/* Full Width Chart Display - Below the 3-column grid */}
        {analytics && (
          <div className="mt-8" id="chart-display">
            <ChartDisplay analytics={analytics} />
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
