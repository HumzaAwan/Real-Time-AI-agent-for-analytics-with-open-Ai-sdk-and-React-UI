import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Clock, Play, Timer } from 'lucide-react';

const QuickRecordPanel = ({ isConnected, isLoading, onQuickRecord }) => {
  const [duration, setDuration] = useState(5);
  const [isQuickRecording, setIsQuickRecording] = useState(false);

  const handleQuickRecord = async () => {
    if (duration < 1 || duration > 60) return;
    
    setIsQuickRecording(true);
    try {
      await onQuickRecord(duration);
    } finally {
      setIsQuickRecording(false);
    }
  };

  const durationOptions = [3, 5, 10, 15, 30];

  return (
    <motion.div 
      className="card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.3 }}
    >
      <div className="flex items-center mb-4">
        <div className="p-2 bg-blue-100 text-blue-600 rounded-lg mr-3">
          <Clock className="w-5 h-5" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-gray-800">Quick Recording</h3>
          <p className="text-sm text-gray-300">
            Record for a specific duration automatically
          </p>
        </div>
      </div>

      <div className="space-y-4">
        {/* Duration Selection */}
        <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
          Recording Duration
        </label>
          <div className="grid grid-cols-5 gap-2">
            {durationOptions.map((option) => (
              <motion.button
                key={option}
                onClick={() => setDuration(option)}
                className={`p-2 rounded-lg text-sm font-medium transition-all ${
                  duration === option
                    ? 'bg-primary-100 text-primary-700 border-2 border-primary-300'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                }`}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                {option}s
              </motion.button>
            ))}
          </div>
        </div>

        {/* Custom Duration Input */}
        <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
          Custom Duration (1-60 seconds)
        </label>
          <div className="flex items-center space-x-3">
            <input
              type="number"
              min="1"
              max="60"
              value={duration}
              onChange={(e) => setDuration(Math.min(60, Math.max(1, parseInt(e.target.value) || 1)))}
              className="input-field flex-1"
              disabled={isLoading || isQuickRecording}
            />
            <Timer className="w-5 h-5 text-gray-400" />
          </div>
        </div>

        {/* Quick Record Button */}
        <motion.button
          onClick={handleQuickRecord}
          disabled={!isConnected || isLoading || isQuickRecording}
          className="w-full btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
        >
          {isQuickRecording ? (
            <div className="flex items-center justify-center">
              <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
              Recording for {duration}s...
            </div>
          ) : (
            <>
              <Play className="w-5 h-5 mr-2" />
              Start {duration}s Recording
            </>
          )}
        </motion.button>

        {/* Quick Record Status */}
        {isQuickRecording && (
          <motion.div 
            className="p-3 bg-blue-50 border border-blue-200 rounded-lg"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.3 }}
          >
            <div className="flex items-center justify-center text-blue-700">
              <div className="w-3 h-3 bg-blue-500 rounded-full mr-3 animate-pulse"></div>
              <span className="font-medium">Quick recording in progress...</span>
            </div>
            <p className="text-center text-sm text-blue-600 mt-2">
              Recording for {duration} seconds. Please wait...
            </p>
          </motion.div>
        )}

        {/* Info */}
        <div className="p-3 bg-gray-50 rounded-lg">
          <p className="text-xs text-gray-300 text-center">
            Quick recording automatically starts and stops after the specified duration.
            Perfect for hands-free operation.
          </p>
        </div>
      </div>
    </motion.div>
  );
};

export default QuickRecordPanel;
