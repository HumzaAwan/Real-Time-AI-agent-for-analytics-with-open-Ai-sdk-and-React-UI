import React from 'react';
import { motion } from 'framer-motion';
import { 
  Mic, 
  Brain, 
  FileText, 
  Bot, 
  Wrench, 
  BarChart3, 
  Monitor,
  CheckCircle,
  Clock
} from 'lucide-react';

const WorkflowDisplay = ({ currentStage, isRecording, isProcessingAnalytics, isConnected }) => {
  // Define workflow stages with their icons and descriptions
  const workflowStages = [
    {
      id: 'recording',
      icon: Mic,
      label: 'Recording',
      description: 'Capturing audio input',
      color: 'blue'
    },
    {
      id: 'stt_processing',
      icon: Brain,
      label: 'STT Processing',
      description: 'Converting speech to text',
      color: 'purple'
    },
    {
      id: 'text_processing',
      icon: FileText,
      label: 'Text Processing',
      description: 'Processing transcription',
      color: 'green'
    },
    {
      id: 'llm_processing',
      icon: Bot,
      label: 'LLM Processing',
      description: 'AI analysis & response',
      color: 'indigo'
    },
    {
      id: 'tool_calling',
      icon: Wrench,
      label: 'Tool Calling',
      description: 'Executing analytics tools',
      color: 'orange'
    },
    {
      id: 'generating_graph',
      icon: BarChart3,
      label: 'Generating Graph',
      description: 'Creating visualization',
      color: 'pink'
    },
    {
      id: 'displaying_graph',
      icon: Monitor,
      label: 'Displaying Graph',
      description: 'Showing results',
      color: 'emerald'
    }
  ];

  // Get current stage index for progress calculation
  const getCurrentStageIndex = () => {
    return workflowStages.findIndex(stage => stage.id === currentStage);
  };

  // Determine stage state
  const getStageState = (stageId, index) => {
    const currentIndex = getCurrentStageIndex();
    
    if (currentIndex === -1) return 'waiting';
    if (index < currentIndex) return 'completed';
    if (index === currentIndex) return 'active';
    return 'waiting';
  };

  // Get stage-specific colors and effects
  const getStageStyles = (stage, state) => {
    const baseColors = {
      blue: { bg: 'bg-blue-500/20', border: 'border-blue-500/40', glow: 'shadow-blue-500/50' },
      purple: { bg: 'bg-purple-500/20', border: 'border-purple-500/40', glow: 'shadow-purple-500/50' },
      green: { bg: 'bg-green-500/20', border: 'border-green-500/40', glow: 'shadow-green-500/50' },
      indigo: { bg: 'bg-indigo-500/20', border: 'border-indigo-500/40', glow: 'shadow-indigo-500/50' },
      orange: { bg: 'bg-orange-500/20', border: 'border-orange-500/40', glow: 'shadow-orange-500/50' },
      pink: { bg: 'bg-pink-500/20', border: 'border-pink-500/40', glow: 'shadow-pink-500/50' },
      emerald: { bg: 'bg-emerald-500/20', border: 'border-emerald-500/40', glow: 'shadow-emerald-500/50' }
    };

    const colors = baseColors[stage.color];
    
    switch (state) {
      case 'active':
        return {
          container: `bg-white/10 backdrop-blur-sm border-2 ${colors.border} ${colors.glow} shadow-lg`,
          icon: `text-${stage.color}-400`,
          label: 'text-white font-semibold',
          description: 'text-gray-300',
          animation: 'animate-pulse'
        };
      case 'completed':
        return {
          container: `bg-white/5 backdrop-blur-sm border-2 border-green-500/60 shadow-green-500/30`,
          icon: 'text-green-400',
          label: 'text-green-300 font-medium',
          description: 'text-gray-400',
          animation: ''
        };
      case 'waiting':
        return {
          container: 'bg-white/5 backdrop-blur-sm border border-gray-500/30',
          icon: 'text-gray-500',
          label: 'text-gray-400 font-medium',
          description: 'text-gray-500',
          animation: ''
        };
      default:
        return {
          container: 'bg-white/5 backdrop-blur-sm border border-gray-500/30',
          icon: 'text-gray-500',
          label: 'text-gray-400 font-medium',
          description: 'text-gray-500',
          animation: ''
        };
    }
  };

  // Render individual workflow stage
  const renderWorkflowStage = (stage, index) => {
    const state = getStageState(stage.id, index);
    const styles = getStageStyles(stage, state);
    const IconComponent = stage.icon;

    return (
      <motion.div
        key={stage.id}
        className={`relative p-4 rounded-xl transition-all duration-300 ${styles.container} ${styles.animation}`}
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: index * 0.1 }}
        whileHover={{ scale: 1.02 }}
      >
        {/* Connection line to next stage */}
        {index < workflowStages.length - 1 && (
          <div className="absolute top-1/2 -right-2 w-4 h-0.5 bg-gradient-to-r from-gray-400/50 to-transparent transform -translate-y-1/2" />
        )}
        
        {/* Stage content */}
        <div className="flex items-center space-x-3">
          <div className="relative">
            <IconComponent className={`w-6 h-6 ${styles.icon}`} />
            
            {/* Status indicator */}
            {state === 'active' && (
              <motion.div
                className="absolute -top-1 -right-1 w-3 h-3 bg-green-400 rounded-full"
                animate={{ scale: [1, 1.2, 1] }}
                transition={{ duration: 1, repeat: Infinity }}
              />
            )}
            
            {state === 'completed' && (
              <CheckCircle className="absolute -top-1 -right-1 w-3 h-3 text-green-400" />
            )}
          </div>
          
          <div className="flex-1 min-w-0">
            <div className={`text-sm ${styles.label}`}>
              {stage.label}
            </div>
            <div className={`text-xs ${styles.description}`}>
              {stage.description}
            </div>
          </div>
        </div>

        {/* Progress indicator for active stage */}
        {state === 'active' && (
          <motion.div
            className="absolute bottom-0 left-0 h-1 bg-gradient-to-r from-transparent via-current to-transparent rounded-full"
            initial={{ width: 0 }}
            animate={{ width: '100%' }}
            transition={{ duration: 2, repeat: Infinity }}
            style={{ color: 'inherit' }}
          />
        )}
      </motion.div>
    );
  };

  // Auto-update workflow stage based on app state
  React.useEffect(() => {
    // This will be controlled by the parent component
    // The currentStage prop will determine which stage is active
  }, [currentStage]);

  return (
    <motion.div
      className="card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.2 }}
    >
      <div className="flex items-center mb-4">
        <div className="p-2 rounded-lg mr-3 bg-gradient-to-br from-blue-500/20 to-purple-500/20 border border-blue-500/30">
          <BarChart3 className="w-5 h-5 text-blue-400" />
        </div>
        <div className="flex-1">
          <h3 className="text-lg font-semibold text-gray-800">Workflow Status</h3>
          <p className="text-sm text-gray-300">
            {currentStage ? `Currently: ${workflowStages.find(s => s.id === currentStage)?.label}` : 'Ready to start'}
          </p>
        </div>
        <div className={`flex items-center px-2 py-1 rounded-full text-xs font-medium ${
          isConnected 
            ? 'bg-green-100 text-green-700 border border-green-200' 
            : 'bg-red-100 text-red-700 border border-red-200'
        }`}>
          <div className={`w-2 h-2 rounded-full mr-1 ${
            isConnected ? 'bg-green-500' : 'bg-red-500'
          }`}></div>
          {isConnected ? 'Connected' : 'Disconnected'}
        </div>
      </div>

      <div className="space-y-3">
        {workflowStages.map((stage, index) => renderWorkflowStage(stage, index))}
      </div>

      {/* Workflow summary */}
      <div className="mt-4 p-3 bg-gray-50/50 rounded-lg border border-gray-200/30">
        <div className="flex items-center justify-between text-sm">
          <span className="text-gray-600">Progress:</span>
          <span className="text-gray-800 font-medium">
            {currentStage ? `${Math.round(((getCurrentStageIndex() + 1) / workflowStages.length) * 100)}%` : '0%'}
          </span>
        </div>
        
        {/* Progress bar */}
        <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
          <motion.div
            className="bg-gradient-to-r from-blue-500 to-purple-500 h-2 rounded-full"
            initial={{ width: 0 }}
            animate={{ width: currentStage ? `${((getCurrentStageIndex() + 1) / workflowStages.length) * 100}%` : '0%' }}
            transition={{ duration: 0.5, ease: 'easeOut' }}
          />
        </div>
      </div>
    </motion.div>
  );
};

export default WorkflowDisplay;
