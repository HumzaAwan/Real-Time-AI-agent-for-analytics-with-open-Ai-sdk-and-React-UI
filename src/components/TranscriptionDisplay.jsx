import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { FileText, Copy, Check, Mic } from 'lucide-react';

const TranscriptionDisplay = ({ transcription, isRecording }) => {
  const copyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(transcription);
      // You could add a toast notification here
    } catch (err) {
      console.error('Failed to copy text: ', err);
    }
  };

  return (
    <motion.div 
      className="card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.5 }}
    >
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center">
          <div className={`p-2 rounded-lg mr-3 ${
            isRecording 
              ? 'bg-red-100 text-red-600 animate-pulse' 
              : transcription 
                ? 'bg-green-100 text-red' 
                : 'bg-gray-100 text--red'
          }`}>
            {isRecording ? <Mic className="w-5 h-5" /> : <FileText className="w-5 h-5" />}
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-800">Transcription</h3>
            <p className="text-sm text-gray-300">
              {isRecording 
                ? 'Recording in progress...' 
                : transcription 
                  ? 'Your transcribed speech' 
                  : 'Transcription will appear here'
              }
            </p>
          </div>
        </div>

        {transcription && (
          <motion.button
            onClick={copyToClipboard}
            className="p-2 text-black hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            title="Copy to clipboard"
          >
            <Copy className="w-4 h-4" />
          </motion.button>
        )}
      </div>

      <AnimatePresence mode="wait">
        {isRecording ? (
          <motion.div
            key="recording"
            className="p-6 bg-red-50 border border-red-200 rounded-lg text-center"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            transition={{ duration: 0.3 }}
          >
            <div className="flex items-center justify-center mb-3">
              <div className="w-3 h-3 bg-red-500 rounded-full mr-3 animate-pulse"></div>
              <span className="text-red-700 font-medium">Recording...</span>
              <div className="w-3 h-3 bg-red-500 rounded-full ml-3 animate-pulse"></div>
            </div>
            <p className="text-red-600 text-sm">
              Speak now! Your transcription will appear here when you stop recording.
            </p>
          </motion.div>
        ) : transcription ? (
          <motion.div
            key="transcription"
            className="p-4 bg-green-50 border border-green-200 rounded-lg"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
          >
            <div className="flex items-start space-x-3">
              <Check className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
              <div className="flex-1">
                <p className="text-green-800 font-medium mb-2">Transcription Complete</p>
                <div className="bg-white p-3 rounded-lg border border-green-200">
                  <p className="text-gray-800 leading-relaxed">
                    "{transcription}"
                  </p>
                </div>
                <p className="text-green-600 text-xs mt-2">
                  Click the copy button above to copy this text to your clipboard.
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
            <FileText className="w-12 h-12 text-gray-300 mx-auto mb-3" />
            <p className="text-red-300 text-sm">
              No transcription yet
            </p>
            <p className="text-gray-400 text-xs mt-1">
              Start recording to see your transcribed speech here
            </p>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Character Count */}
      {transcription && (
        <motion.div 
          className="mt-3 text-right"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
        >
          <span className="text-xs text-gray-500">
            {transcription.length} characters
          </span>
        </motion.div>
      )}
    </motion.div>
  );
};

export default TranscriptionDisplay;
