import React from 'react';
import { motion } from 'framer-motion';
import { Mic, Square, Activity, Heart, Info } from 'lucide-react';

const RecordingControls = ({ 
  isConnected, 
  isRecording, 
  isLoading, 
  onStartRecording, 
  onStopRecording, 
  onCheckHealth, 
  onGetStatus 
}) => {
  return (
    <motion.div 
      className="card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.2 }}
    >
      <div className="flex items-center mb-4">
        <div className={`p-2 rounded-lg mr-3 ${
          isRecording 
            ? 'bg-red-100 text-red-600 animate-pulse' 
            : 'bg-gray-100 text-gray-600'
        }`}>
          <Mic className="w-5 h-5" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-gray-800">Recording Controls</h3>
          <p className="text-sm text-gray-300">
            {isRecording ? 'Recording in progress...' : 'Control your recording sessions'}
          </p>
        </div>
      </div>

      <div className="space-y-4">
        {/* Main Recording Controls */}
        <div className="grid grid-cols-2 gap-3">
          <motion.button
            onClick={onStartRecording}
            disabled={!isConnected || isRecording || isLoading}
            className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
          >
            <Mic className="w-5 h-5 mr-2" />
            Start Recording
          </motion.button>

          <motion.button
            onClick={onStopRecording}
            disabled={!isConnected || !isRecording || isLoading}
            className="btn-danger disabled:opacity-50 disabled:cursor-not-allowed"
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
          >
            <Square className="w-5 h-5 mr-2" />
            Stop Recording
          </motion.button>
        </div>

        {/* Recording Status Indicator */}
        {isRecording && (
          <motion.div 
            className="p-4 bg-red-50 border border-red-200 rounded-lg"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.3 }}
          >
            <div className="flex items-center justify-center text-red-700">
              <div className="w-3 h-3 bg-red-500 rounded-full mr-3 animate-pulse"></div>
              <span className="font-medium">Recording in progress...</span>
              <div className="w-3 h-3 bg-red-500 rounded-full ml-3 animate-pulse"></div>
            </div>
            <p className="text-center text-sm text-red-600 mt-2">
              Speak now! Click "Stop Recording" when you're done.
            </p>
          </motion.div>
        )}

        {/* Server Management Controls */}
        <div className="pt-4 border-t border-gray-200">
          <h4 className="text-sm font-medium text-gray-300 mb-3">Server Management</h4>
          <div className="grid grid-cols-2 gap-3">
            <motion.button
              onClick={onCheckHealth}
              disabled={!isConnected || isLoading}
              className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              <Heart className="w-4 h-4 mr-2" />
              Health Check
            </motion.button>

            <motion.button
              onClick={onGetStatus}
              disabled={!isConnected || isLoading}
              className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              <Info className="w-4 h-4 mr-2" />
              Get Status
            </motion.button>
          </div>
        </div>

        {/* Loading Indicator */}
        {isLoading && (
          <motion.div 
            className="flex items-center justify-center p-3 bg-blue-50 border border-blue-200 rounded-lg"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.3 }}
          >
            <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600 mr-3"></div>
            <span className="text-blue-700 font-medium">Processing...</span>
          </motion.div>
        )}
      </div>
    </motion.div>
  );
};

export default RecordingControls;
