# =============================================================================
# FASTER WHISPER SYSTEM CONFIGURATION
# =============================================================================
# Copy this file to config.py and modify the values as needed
# =============================================================================

# =============================================================================
# LLM SERVER CONFIGURATION (server_side.py)
# =============================================================================
OLLAMA_CONFIG = {
    'base_url': 'http://localhost:11434/v1',
    'api_key': 'ollama',
    'model': 'gpt-oss:20b'
}

# =============================================================================
# STT SERVER CONFIGURATION (stt_server.py)
# =============================================================================
STT_CONFIG = {
    'model_size': 'medium',
    'device_index': 0,
    'language': 'en',
    'port': 5002,
    'chunk_size': 1024,
    'format': 'paInt16',
    'channels': 1,
    'original_rate': 44100,
    'target_rate': 16000
}

# =============================================================================
# CSV ANALYTICS SERVER CONFIGURATION (csv_ana_server.py)
# =============================================================================
CSV_ANALYTICS_CONFIG = {
    'csv_file_path': 'Generated_Trip_Data.csv',
    'port': 5001,
    'llm_server_url': 'http://localhost:5000/chat',
    'charts_directory': 'charts'
}

# =============================================================================
# FRONTEND CONFIGURATION
# =============================================================================
FRONTEND_CONFIG = {
    'stt_server_url': 'http://localhost:5002',
    'csv_analytics_url': 'http://localhost:5001',
    'llm_server_url': 'http://localhost:5000',
    'port': 3000
}

# =============================================================================
# WORKFLOW CONFIGURATION
# =============================================================================
WORKFLOW_CONFIG = {
    'update_interval': 1000,  # milliseconds
    'timeout': 30000,         # milliseconds
    'enable_logging': True,
    'stages': [
        'recording',
        'stt_processing', 
        'text_processing',
        'llm_processing',
        'tool_calling',
        'generating_graph',
        'displaying_graph'
    ]
}

# =============================================================================
# DEBUG AND LOGGING
# =============================================================================
DEBUG_CONFIG = {
    'debug_mode': False,
    'log_level': 'INFO',
    'enable_workflow_logging': True,
    'enable_audio_logging': False,
    'enable_analytics_logging': True
}

# =============================================================================
# SERVER STARTUP ORDER
# =============================================================================
SERVER_STARTUP_ORDER = [
    {
        'name': 'LLM Server',
        'script': 'server_side.py',
        'port': 5000,
        'delay': 3,
        'dependencies': []
    },
    {
        'name': 'CSV Analytics Server',
        'script': 'csv_ana_server.py',
        'port': 5001,
        'delay': 3,
        'dependencies': ['LLM Server']
    },
    {
        'name': 'STT Server',
        'script': 'stt_server.py',
        'port': 5002,
        'delay': 3,
        'dependencies': ['CSV Analytics Server']
    }
]
