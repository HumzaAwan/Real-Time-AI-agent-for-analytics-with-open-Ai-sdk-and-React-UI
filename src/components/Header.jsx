import React from 'react';
import { motion } from 'framer-motion';
import { Mic, Sparkles, Zap } from 'lucide-react';

const Header = () => {
  return (
    <motion.header 
      className="text-center"
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
    >
      <div className="flex items-center justify-center mb-4">
        <motion.div
          className="p-3 bg-gradient-to-r from-[rgba(59,104,134,0.4)] to-[rgb(112,190,250)] rounded-2xl mr-4"
          animate={{ 
            scale: [1, 1.1, 1],
            rotate: [0, 5, -5, 0]
          }}
          transition={{ 
            duration: 3,
            repeat: Infinity,
            repeatType: "reverse"
          }}
        >
          <Mic className="w-8 h-8 text-white" />
        </motion.div>
        
        <div>
          <motion.h1 
            className="text-4xl font-bold text-gradient-white"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2, duration: 0.6 }}
          >
            STT Client
          </motion.h1>
          <motion.p 
            className="text-lg text-white/90 mt-1"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.4, duration: 0.6 }}
          >
            Beautiful Speech-to-Text Interface
          </motion.p>
        </div>
      </div>
      
      <motion.div 
        className="flex items-center justify-center space-x-6 text-sm text-white/80"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.6, duration: 0.6 }}
      >
        <div className="flex items-center">
          <Sparkles className="w-4 h-4 mr-2 text-yellow-300" />
          Powered by Whisper AI
        </div>
        <div className="flex items-center">
          <Zap className="w-4 h-4 mr-2 text-[rgb(112,190,250)]" />
          Real-time Transcription
        </div>
      </motion.div>
    </motion.header>
  );
};

export default Header;
