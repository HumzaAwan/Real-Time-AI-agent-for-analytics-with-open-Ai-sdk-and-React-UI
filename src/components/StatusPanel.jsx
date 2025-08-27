import React from 'react';
import { motion } from 'framer-motion';
import { Server, Database, Globe, Activity } from 'lucide-react';

const StatusPanel = ({ status }) => {
  const hasStatus = Object.keys(status).length > 0;

  const statusItems = [
    {
      key: 'recording',
      label: 'Recording Status',
      icon: Activity,
      value: status.recording ? 'Active' : 'Inactive',
      color: status.recording ? 'text-green-600' : 'text-gray-600',
      bgColor: status.recording ? 'bg-green-100' : 'bg-gray-100',
      borderColor: status.recording ? 'border-green-200' : 'border-gray-200'
    },
    {
      key: 'model',
      label: 'Whisper Model',
      icon: Database,
      value: status.model || 'Unknown',
      color: 'text-blue-600',
      bgColor: 'bg-blue-100',
      borderColor: 'border-blue-200'
    },
    {
      key: 'language',
      label: 'Language',
      icon: Globe,
      value: status.language || 'Unknown',
      color: 'text-purple-600',
      bgColor: 'bg-purple-100',
      borderColor: 'border-purple-200'
    }
  ];

  return (
    <motion.div 
      className="card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.4 }}
    >
      <div className="flex items-center mb-4">
        <div className="p-2 bg-indigo-100 text-indigo-600 rounded-lg mr-3">
          <Server className="w-5 h-5" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-gray-800">Server Status</h3>
          <p className="text-sm text-gray-300">
            Current server configuration and status
          </p>
        </div>
      </div>

      {hasStatus ? (
        <div className="space-y-3">
          {statusItems.map((item) => (
            <motion.div
              key={item.key}
              className={`p-3 rounded-lg border ${item.bgColor} ${item.borderColor}`}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.1 }}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center">
                  <item.icon className={`w-4 h-4 mr-2 ${item.color}`} />
                  <span className="text-sm font-medium text-gray-800">
                    {item.label}
                  </span>
                </div>
                <span className={`text-sm font-semibold ${item.color}`}>
                  {item.value}
                </span>
              </div>
            </motion.div>
          ))}

          {/* Analytics URL */}
          {status.csv_analytics_url && (
            <motion.div
              className="p-3 rounded-lg border bg-amber-50 border-amber-200"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2 }}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center">
                  <Database className="w-4 h-4 mr-2 text-amber-600" />
                  <span className="text-sm font-medium text-gray-800">
                    Analytics URL
                  </span>
                </div>
                <span className="text-sm font-semibold text-amber-600">
                  Connected
                </span>
              </div>
              <p className="text-xs text-amber-600 mt-1 truncate">
                {status.csv_analytics_url}
              </p>
            </motion.div>
          )}
        </div>
      ) : (
        <motion.div 
          className="text-center py-8"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
        >
          <Server className="w-12 h-12 text-gray-300 mx-auto mb-3" />
          <p className="text-gray-500 text-sm">
            Connect to a server to see status information
          </p>
        </motion.div>
      )}

      {/* Connection Status */}
      <div className="mt-4 pt-4 border-t border-gray-200">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-800">Connection</span>
          <div className="flex items-center">
            <div className={`w-2 h-2 rounded-full mr-2 ${
              hasStatus ? 'bg-green-500' : 'bg-gray-400'
            }`}></div>
            <span className={`text-sm ${
              hasStatus ? 'text-green-600' : 'text-gray-500'
            }`}>
              {hasStatus ? 'Connected' : 'Disconnected'}
            </span>
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default StatusPanel;
