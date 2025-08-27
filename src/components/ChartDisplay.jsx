import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { BarChart3, TrendingUp, PieChart, Activity } from 'lucide-react';

const ChartDisplay = ({ analytics }) => {
  const [chartType, setChartType] = useState('bar');
  const [chartImage, setChartImage] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    console.log('ChartDisplay received analytics:', analytics);
    
    // Handle different analytics data structures
    if (analytics?.response) {
      console.log('Analytics response structure:', analytics.response);
      
      // Check if chart filename is directly in the response object
      if (analytics.response.chart) {
        const chartFilename = analytics.response.chart;
        console.log('Found chart filename in response.chart:', chartFilename);
        fetchChartImage(chartFilename);
        return;
      }
      
      // Fallback: try to extract from response text
      let responseText = '';
      
      // Handle both string and object responses
      if (typeof analytics.response === 'string') {
        responseText = analytics.response;
      } else if (typeof analytics.response === 'object' && analytics.response.response) {
        responseText = analytics.response.response;
      }
      
      if (responseText) {
        console.log('Looking for chart filename in response text:', responseText);
        
        // Try simpler pattern: just look for .png files
        const pngMatch = responseText.match(/([a-zA-Z0-9_-]+\.png)/);
        console.log('PNG file match:', pngMatch);
        
        if (pngMatch) {
          const chartFilename = pngMatch[1];
          console.log('Found PNG filename in text:', chartFilename);
          fetchChartImage(chartFilename);
        } else {
          console.log('No chart filename found in response text');
          setError('No chart file found in analytics response');
        }
      } else {
        console.log('No response text found');
        setError('No response data available for chart generation');
      }
    } else if (analytics?.error) {
      console.log('Analytics error received:', analytics.error);
      setError(`Analytics error: ${analytics.error}`);
    } else {
      console.log('No valid analytics data structure found');
      setError('Invalid analytics data structure');
    }
  }, [analytics]);

  const fetchChartImage = async (filename) => {
    if (!filename) return;
    
    setIsLoading(true);
    setError(null);
    
    try {
      // Create an AbortController for timeout management
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 10000); // 10 second timeout
      
      // Fetch the chart image from the CSV analytics server
      const response = await fetch(`http://localhost:5001/chart/${filename}`, {
        signal: controller.signal
      });
      
      clearTimeout(timeoutId);
      
      if (response.ok) {
        const blob = await response.blob();
        const imageUrl = URL.createObjectURL(blob);
        setChartImage(imageUrl);
      } else {
        throw new Error(`Failed to fetch chart: ${response.status} - ${response.statusText}`);
      }
    } catch (err) {
      console.error('Error fetching chart:', err);
      
      if (err.name === 'AbortError') {
        setError('Chart request timed out. Please check if the CSV Analytics server is running on port 5001.');
      } else if (err.message.includes('Failed to fetch')) {
        setError('Cannot connect to CSV Analytics server. Please ensure it\'s running on http://localhost:5001');
      } else {
        setError(`Failed to load chart: ${err.message}`);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const renderChartImage = () => {
    if (isLoading) {
      return (
        <div className="flex items-center justify-center py-16">
          <div className="animate-spin rounded-full h-24 w-24 border-4 border-blue-500"></div>
          <span className="ml-8 text-2xl text-white font-bold">Loading chart...</span>
        </div>
      );
    }

    if (error) {
      return (
        <div className="flex items-center justify-center py-16 text-red-600">
          <div className="text-center">
            <div className="text-6xl mb-8">⚠️</div>
            <div className="text-2xl font-bold text-red-300">{error}</div>
          </div>
        </div>
      );
    }

    if (chartImage) {
      return (
        <div className="text-center flex flex-col items-center">
          <div className="relative inline-block">
            <img 
              src={chartImage} 
              alt="Analytics Chart" 
              className="max-w-full h-auto rounded-xl shadow-2xl border-2 border-gray-600"
              style={{ 
                maxHeight: '80vh',
                width: 'auto'
              }}
              onLoad={(e) => {
                // Log chart dimensions for debugging
                console.log('Chart loaded with dimensions:', {
                  naturalWidth: e.target.naturalWidth,
                  naturalHeight: e.target.naturalHeight,
                  displayWidth: e.target.offsetWidth,
                  displayHeight: e.target.offsetHeight
                });
              }}
            />
          </div>
          <div className="mt-4 text-lg font-medium text-white section-bg px-6 py-3 rounded-lg border border-[rgba(80,176,250,0.2)]">
            📊 Chart generated by CSV Analytics Server
          </div>
        </div>
      );
    }

    return (
      <div className="flex items-center justify-center py-16 text-slate-300">
        <div className="text-center">
          <div className="text-8xl mb-8">📊</div>
          <div className="text-2xl font-bold text-white">Chart Display</div>
          <div className="text-xl mt-4 text-slate-200 font-medium">
            {error ? (
              <div className="space-y-2">
                <div className="text-red-400">{error}</div>
                <div className="text-sm text-slate-400 mt-2">
                  💡 Troubleshooting tips:
                </div>
                <ul className="text-sm text-slate-400 text-left max-w-md mx-auto space-y-1">
                  <li>• Ensure CSV Analytics server is running on port 5001</li>
                  <li>• Check if the server is accessible at http://localhost:5001</li>
                  <li>• Verify the analytics response contains chart data</li>
                </ul>
              </div>
            ) : (
              'Waiting for analytics data to generate a chart'
            )}
          </div>
        </div>
      </div>
    );
  };

  const chartTypes = [
    { id: 'bar', name: 'Bar Chart', icon: BarChart3 },
    { id: 'line', name: 'Line Chart', icon: TrendingUp },
    { id: 'pie', name: 'Pie Chart', icon: PieChart },
    { id: 'doughnut', name: 'Doughnut Chart', icon: Activity }
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="card p-6 relative"
    >
      <div className="left-border" style={{pointerEvents: 'none'}}></div>
      <div className="right-border" style={{pointerEvents: 'none'}}></div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-xl font-bold text-gray-800 mb-2">
            📊 Data Visualization
          </h3>
          <p className="text-slate-200 text-sm font-medium">
            Interactive charts and analytics from your CSV data
          </p>
        </div>
        
        <div className="flex space-x-2">
          {chartTypes.map((type) => {
            const Icon = type.icon;
            return (
              <button
                key={type.id}
                onClick={() => setChartType(type.id)}
                className={`p-2 rounded-lg transition-all duration-200 ${
                  chartType === type.id
                    ? 'btn-primary text-white shadow-lg scale-105'
                    : 'bg-[hsl(var(--secondary))] text-[hsl(var(--secondary-foreground))] hover:bg-[hsl(var(--accent))] hover:scale-105'
                }`}
                title={type.name}
              >
                <Icon size={20} />
              </button>
            );
          })}
        </div>
      </div>

      {/* Chart Display Area - Dynamic Size Based on Chart Dimensions */}
      <div className="section-bg backdrop-blur-sm rounded-lg border-2 border-[rgba(80,176,250,0.2)] p-6 shadow-2xl overflow-hidden">
        {renderChartImage()}
      </div>

      {/* Chart Information */}
      {chartImage && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
          className="mt-4 p-4 section-bg rounded-lg border border-[rgba(80,176,250,0.2)]"
        >
          <div className="flex items-center text-white">
            <div className="text-lg mr-2">ℹ️</div>
            <div className="text-sm">
              <strong>Chart Source:</strong> CSV Analytics Server (Port 5001)
              <br />
              <strong>Access:</strong> Charts are saved locally and served via HTTP
            </div>
          </div>
        </motion.div>
      )}
    </motion.div>
  );
};

export default ChartDisplay;
