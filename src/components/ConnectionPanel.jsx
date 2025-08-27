import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Wifi, WifiOff, Server, CheckCircle, XCircle } from 'lucide-react';

const ConnectionPanel = ({ serverUrl, isConnected, isLoading, onConnect }) => {
  const [inputUrl, setInputUrl] = useState(serverUrl);

  const handleConnect = () => {
    if (inputUrl.trim()) {
      onConnect(inputUrl.trim());
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleConnect();
    }
  };

  return (
    <motion.div 
      className="card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.1 }}
    >
      <div className="flex items-center mb-4">
        <div className={`p-2 rounded-lg mr-3 ${
          isConnected 
            ? 'bg-green-100 text-green-600' 
            : 'bg-gray-100 text-gray-600'
        }`}>
          {isConnected ? <Wifi className="w-5 h-5" /> : <WifiOff className="w-5 h-5" />}
        </div>
        <div>
          <h3 className="text-lg font-semibold text-gray-800">Server Connection</h3>
          <p className="text-sm text-gray-300">
            {isConnected ? 'Connected to STT Server' : 'Connect to your STT server'}
          </p>
        </div>
      </div>

      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Server URL
          </label>
          <div className="flex">
            <input
              type="text"
              value={inputUrl}
              onChange={(e) => setInputUrl(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="http://localhost:5002"
              className="input-field flex-1 rounded-r-none"
              disabled={isLoading}
            />
            <button
              onClick={handleConnect}
              disabled={isLoading || !inputUrl.trim()}
              className="btn-primary rounded-l-none px-4 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? (
                <div className="flex items-center">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Connecting...
                </div>
              ) : (
                'Connect'
              )}
            </button>
          </div>
        </div>

        <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
          <div className="flex items-center">
            <Server className="w-4 h-4 text-gray-500 mr-2" />
            <span className="text-sm text-gray-800">Status</span>
          </div>
          <div className="flex items-center">
            {isConnected ? (
              <>
                <CheckCircle className="w-4 h-4 text-green-500 mr-1" />
                <span className="text-sm text-green-600 font-medium">Connected</span>
              </>
            ) : (
              <>
                <XCircle className="w-4 h-4 text-red-500 mr-1" />
                <span className="text-sm text-red-600 font-medium">Disconnected</span>
              </>
            )}
          </div>
        </div>

        {isConnected && (
          <motion.div 
            className="p-3 bg-green-50 border border-green-200 rounded-lg"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.3 }}
          >
            <div className="flex items-center text-green-700">
              <CheckCircle className="w-4 h-4 mr-2" />
              <span className="text-sm font-medium">
                Successfully connected to {serverUrl}
              </span>
            </div>
          </motion.div>
        )}
      </div>
    </motion.div>
  );
};

export default ConnectionPanel;
