import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { BarChart3, Copy, Check, AlertCircle } from 'lucide-react';

const AnalyticsDisplay = ({ analytics }) => {
  const copyToClipboard = async () => {
    try {
      const textToCopy = analytics.response || analytics.error || '';
      if (textToCopy && typeof textToCopy === 'string') {
        await navigator.clipboard.writeText(textToCopy);
        // You could add a toast notification here
      }
    } catch (err) {
      console.error('Failed to copy text: ', err);
    }
  };

  // Safety check - if analytics is null or undefined, don't render
  if (!analytics) {
    return null;
  }

  // Additional safety checks to prevent crashes
  try {
    // Validate analytics object structure
    if (typeof analytics !== 'object') {
      console.error('Analytics is not an object:', analytics);
      return null;
    }

    // Check if response is too large and might cause crashes
    if (analytics.response && typeof analytics.response === 'string' && analytics.response.length > 100000) {
      console.warn('Analytics response is very large, truncating to prevent crashes');
      analytics.response = analytics.response.substring(0, 100000) + '\n\n... [truncated to prevent crashes]';
    }
  } catch (error) {
    console.error('Error validating analytics data:', error);
    return null;
  }

  return (
    <motion.div 
      className="card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.6 }}
    >
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center">
          <div className={`p-2 rounded-lg mr-3 ${
            analytics.response 
              ? 'bg-green-100 text-green-600' 
              : analytics.error 
                ? 'bg-red-100 text-red-600'
                : 'bg-gray-100 text-gray-600'
          }`}>
            <BarChart3 className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-800">Analytics Response</h3>
            <p className="text-sm text-gray-300">
              {analytics.response 
                ? 'Analytics data received' 
                : analytics.error 
                  ? 'Analytics error occurred'
                  : 'Analytics response'
              }
            </p>
          </div>
        </div>

        {((analytics.response && typeof analytics.response === 'string') || (analytics.error && typeof analytics.error === 'string')) && (
          <motion.button
            onClick={copyToClipboard}
            className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            title="Copy to clipboard"
          >
            <Copy className="w-4 h-4" />
          </motion.button>
        )}
      </div>

      <AnimatePresence mode="wait">
        {analytics.response && typeof analytics.response === 'string' ? (
          <motion.div
            key="success"
            className="p-4 bg-green-50 border border-green-200 rounded-lg"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
          >
            <div className="flex items-start space-x-3">
              <Check className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
              <div className="flex-1">
                <p className="text-green-800 font-medium mb-2">Analytics Success</p>
                <div className="bg-white p-3 rounded-lg border border-green-200 max-h-64 overflow-y-auto">
                  <pre className="text-gray-800 text-sm whitespace-pre-wrap font-sans break-words">
                    {analytics.response}
                  </pre>
                </div>
                <div className="flex items-center justify-between mt-2">
                  <p className="text-green-600 text-xs">
                    Click the copy button above to copy this response to your clipboard.
                  </p>
                  <span className="text-xs text-gray-500">
                    {analytics.response && typeof analytics.response === 'string' ? analytics.response.length.toLocaleString() : '0'} characters
                  </span>
                </div>
              </div>
            </div>
          </motion.div>
        ) : analytics.error && typeof analytics.error === 'string' ? (
          <motion.div
            key="error"
            className="p-4 bg-red-50 border border-red-200 rounded-lg"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
          >
            <div className="flex items-start space-x-3">
              <AlertCircle className="w-5 h-5 text-red-600 mt-0.5 flex-shrink-0" />
              <div className="flex-1">
                <p className="text-red-800 font-medium mb-2">Analytics Error</p>
                <div className="bg-white p-3 rounded-lg border border-red-200">
                  <p className="text-red-700 text-sm">
                    {analytics.error}
                  </p>
                </div>
                <p className="text-red-600 text-xs mt-2">
                  There was an error processing your analytics request.
                </p>
              </div>
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="empty"
            className="p-8 bg-gray-50 border-2 border-dashed border-gray-300 rounded-lg text-center"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.3 }}
          >
            <BarChart3 className="w-12 h-12 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-500 text-sm">
              No analytics data yet
            </p>
            <p className="text-gray-400 text-xs mt-1">
              Analytics response will appear here after transcription
            </p>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Response Info */}
      {analytics.response && (
        <motion.div 
          className="mt-3 text-right"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
        >
          <span className="text-xs text-gray-500">
            {analytics.response.length} characters
          </span>
        </motion.div>
      )}
    </motion.div>
  );
};

export default AnalyticsDisplay;
