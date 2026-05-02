# VELIX AI - Advanced Voice-Controlled AI Assistant

A sophisticated voice-controlled AI assistant built with Python, featuring advanced natural language processing, real-time web search, application automation, and a modern PyQt5 GUI interface.

## 🌟 Key Features

### Core Capabilities
- **🎤 Voice Control**: Natural speech recognition using Google Speech API
- **🤖 AI Chatbot**: Advanced conversational AI powered by Groq LLM
- **🔍 Real-time Search**: Web search with up-to-date information via Serper API
- **🖥️ Application Automation**: Control applications, system functions, and browser
- **🔊 Text-to-Speech**: Natural voice responses using Microsoft Edge TTS
- **🎨 Image Generation**: AI-powered image creation with Replicate API
- **✨ Modern GUI**: PyQt5-based interface with animated assistant
- **⚡ Multi-threading**: Smooth performance with safe QThread implementation

### Advanced Features
- **🧠 Intelligent Decision Making**: Cohere-powered query classification
- **📝 Content Creation**: Generate letters, emails, code, and documents
- **🎵 Media Control**: Play music, search YouTube, control system audio
- **📅 Smart Reminders**: Set reminders with natural language
- **🌐 Multi-language Support**: Configurable voice and language settings
- **💾 Persistent Chat History**: JSON-based conversation logging

## 📋 System Requirements

- **Python**: 3.8 or higher
- **Operating System**: Windows 10/11 (recommended)
- **RAM**: 4GB minimum (8GB recommended)
- **Storage**: 500MB free space
- **Internet**: Required for API services
- **Microphone**: For voice input functionality
- **Virtual Environment**: Strongly recommended

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd "VELIX AI"

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows

# Install dependencies
pip install -r Requirements.txt
```

### 2. Configuration

Edit the `.env` file with your API credentials:

```env
# AI Service Keys
CohereAPIKey=your_cohere_api_key
GroqAPIKey=your_groq_api_key
SerperAPIKey=your_serper_api_key
REPLICATE_API_TOKEN=your_replicate_token

# User Configuration
Username=Your Name
Assistantname=Assistant Name
Assistant_Voice=en-US-JennyNeural

# Optional Settings
InputLanguage=en
```

### 3. Launch Application

```bash
python main.py
```

## 🎯 Voice Command Examples

### General Conversation
```
"How are you?"
"What is machine learning?"
"Tell me a joke"
"Thanks, that was helpful"
```

### Real-time Information
```
"What's the weather today?"
"Latest news about technology"
"Who is the current president?"
"What time is it?"
```

### Application Control
```
"Open Chrome"
"Close Notepad"
"Play Spotify"
"Open VS Code and Chrome"
```

### Web Search & Media
```
"Search for Python tutorials"
"Play Shape of You by Ed Sheeran"
"YouTube search for cooking videos"
"Google search machine learning"
```

### System Commands
```
"Volume up"
"Mute audio"
"Unmute system"
"Volume down"
```

### Content Creation
```
"Write an application for sick leave"
"Create a poem about nature"
"Generate an email about meeting"
"Write a Python script for automation"
```

### Image Generation
```
"Generate image of a lion"
"Create picture of sunset at beach"
"Generate image of futuristic city"
```

## 🏗️ Architecture Overview

### Project Structure
```
VELIX AI/
├── Backend/                    # Core functionality modules
│   ├── Automation.py          # System and application control
│   ├── Chatbot.py             # Conversational AI logic
│   ├── ImageGeneration.py     # AI image creation
│   ├── MicWorker.py           # QThread-based speech worker
│   ├── Model.py               # Decision-making engine (Cohere)
│   ├── RealtimeSearchEngine.py # Web search integration
│   ├── SpeechToText.py        # Voice recognition (Google API)
│   └── TextToSpeech.py        # Voice synthesis (Edge TTS)
├── Frontend/                  # GUI components
│   ├── Files/                # Temporary data files
│   ├── Graphics/             # UI assets and animations
│   └── GUI.py                # Main interface (PyQt5)
├── Data/                     # User data and generated content
│   ├── ChatLog.json         # Conversation history
│   ├── *.txt                # Generated content files
│   └── *.png                # Generated images
├── Model/                    # AI models (Vosk for local STT)
├── .env                      # Configuration file
├── Requirements.txt          # Python dependencies
└── main.py                  # Application entry point
```

### Core Components

#### 1. Decision Making Model (`Backend/Model.py`)
- Uses Cohere API for intelligent query classification
- Categorizes queries into: general, realtime, automation, content, etc.
- Handles multi-task commands (e.g., "Open Chrome and search Python")

#### 2. Speech Processing
- **Speech-to-Text**: Google Speech Recognition API with sounddevice
- **Text-to-Speech**: Microsoft Edge TTS with pygame audio playback
- **Threading**: Safe QThread implementation in `MicWorker.py`

#### 3. AI Services
- **Chatbot**: Groq LLM for conversational responses
- **Real-time Search**: Serper API + DuckDuckGo fallback
- **Image Generation**: Replicate API with Flux model

#### 4. Automation Engine
- Application opening/closing
- System controls (volume, mute)
- Web search and media playback
- Content generation with LLM

#### 5. GUI Framework
- PyQt5-based modern interface
- Animated assistant (Zyra.gif)
- Dual-screen design (Home/Chat)
- Custom window controls

## 🔧 Technical Details

### Threading Architecture
The microphone functionality uses a safe QThread implementation:

```python
# MicWorker.py - Handles speech recognition in separate thread
class MicWorker(QObject):
    finished = pyqtSignal(str)  # Recognition result
    error = pyqtSignal(str)     # Error handling
    started = pyqtSignal()      # Recognition start

# GUI.py - Thread management
self.thread = QThread()
self.worker = MicWorker()
self.worker.moveToThread(self.thread)
```

### Data Flow
1. **Voice Input** → MicWorker thread captures audio
2. **Speech Recognition** → Google API converts speech to text
3. **Decision Making** → Cohere classifies the query type
4. **Processing** → Appropriate backend module handles the task
5. **Response** → Groq LLM generates answer or automation executes
6. **Voice Output** → Edge TTS converts text to speech
7. **GUI Update** → Results displayed in chat interface

## 📦 Dependencies

### Core Libraries
- `PyQt5` - GUI framework
- `groq` - LLM API integration
- `cohere` - Decision-making AI
- `SpeechRecognition` - Google Speech API wrapper
- `edge-tts` - Text-to-speech engine
- `sounddevice` - Audio capture
- `pygame` - Audio playback

### Utility Libraries
- `python-dotenv` - Environment configuration
- `requests` - HTTP requests
- `beautifulsoup4` - Web scraping
- `selenium` - Browser automation
- `pillow` - Image processing
- `numpy` - Numerical computing
- `keyboard` - System controls
- `pywhatkit` - Media automation
- `rich` - Enhanced console output

## 🛠️ Configuration

### Environment Variables (.env)
```env
# Required API Keys
CohereAPIKey=your_key_here     # Decision making
GroqAPIKey=your_key_here       # Chatbot responses
SerperAPIKey=your_key_here     # Web search
REPLICATE_API_TOKEN=your_token # Image generation

# User Settings
Username=Your Name
Assistantname=Assistant Name
Assistant_Voice=en-US-JennyNeural

# Optional
InputLanguage=en
```

### Voice Configuration
Available Edge TTS voices:
- `en-US-JennyNeural` (Female, US English)
- `en-US-GuyNeural` (Male, US English)
- `en-GB-SoniaNeural` (Female, UK English)
- Many other language options available

## 🐛 Troubleshooting

### Common Issues

#### Microphone Not Working
```bash
# Check microphone permissions
# Verify audio input device in system settings
# Ensure internet connection for Google Speech API
```

#### GUI Not Appearing
```bash
# Run with unbuffered output
python -u main.py

# Check for Python process in Task Manager
# Verify PyQt5 installation
pip install --upgrade PyQt5
```

#### API Errors
```bash
# Verify all API keys in .env file
# Check internet connectivity
# Confirm API rate limits not exceeded
```

#### Import Errors
```bash
# Reinstall all dependencies
pip install -r Requirements.txt --force-reinstall

# Ensure virtual environment is activated
.venv\Scripts\activate
```

### Debug Mode
Enable debug output by running:
```bash
python main.py
```
Debug statements will show:
- Thread lifecycle events
- Speech recognition progress
- API call status
- Error details

## 📚 Development Guide

### Adding New Features

#### 1. New Voice Commands
Modify `Backend/Model.py` to add new decision categories:
```python
funcs = [
    "existing_functions",
    "new_function_name"  # Add new function
]

# Update preamble with new command instructions
preamble = """
... existing instructions ...
-> Respond with 'new_function_name (parameters)' for new functionality
"""
```

#### 2. Additional Automation
Extend `Backend/Automation.py`:
```python
def NewFunction(parameters):
    # Implementation
    return True

# Add to TranslateAndExecute function
elif command.startswith("new_function"):
    fun = asyncio.to_thread(NewFunction, command.removeprefix("new_function"))
    funcs.append(fun)
```

#### 3. GUI Enhancements
Update `Frontend/GUI.py`:
- Add new UI elements to MainWindow class
- Implement new signal/slot connections
- Update styling in QSS sections

#### 4. New AI Capabilities
Create new backend modules:
```python
# Backend/NewFeature.py
def NewFeatureFunction(input_data):
    # Implementation
    return result
```

### Code Standards

#### Naming Conventions
- **Classes**: PascalCase (`ChatBot`, `MainWindow`)
- **Functions**: camelCase (`SpeechRecognition`, `toggleIcon`)
- **Variables**: snake_case (`api_key`, `user_name`)
- **Constants**: UPPER_SNAKE_CASE (`API_KEY`, `MAX_RETRIES`)

#### Error Handling
```python
try:
    # Main logic
    result = operation()
except SpecificException as e:
    logger.error(f"Operation failed: {e}")
    return default_value
except Exception as e:
    logger.critical(f"Unexpected error: {e}")
    raise
```

#### Thread Safety
```python
# Always use proper QThread lifecycle
self.thread = QThread()
self.worker = WorkerClass()
self.worker.moveToThread(self.thread)

# Connect signals properly
self.thread.started.connect(self.worker.run)
self.worker.finished.connect(self.thread.quit)
self.thread.finished.connect(self.thread.deleteLater)
```

## 🔒 Security Considerations

### API Key Management
- Never commit `.env` files to version control
- Use environment variables for sensitive data
- Rotate API keys regularly
- Monitor API usage and costs

### Data Privacy
- Chat logs stored locally in `Data/ChatLog.json`
- No data sent to third parties except API providers
- Audio processed through Google Speech API
- Generated content saved locally

## 📈 Performance Optimization

### Memory Management
- Proper cleanup of QThreads and workers
- File handle management with context managers
- Audio resource cleanup in TTS module
- Temporary file cleanup

### Response Time
- Async processing for I/O operations
- Threaded speech recognition
- Streaming responses from LLM APIs
- Caching for repeated queries

## 📄 License

This project is for educational and personal use. See individual API provider terms for commercial usage restrictions.

## 🤝 Contributing

### How to Contribute
1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests if applicable
5. Submit a pull request

### Code Review Process
- All PRs require review
- Follow coding standards
- Include documentation updates
- Test on multiple Windows versions

## 🆘 Support

### Getting Help
- Check the Troubleshooting section above
- Review the documentation
- Search existing issues
- Open a new issue with detailed information

### Reporting Issues
When reporting bugs, include:
- Operating system and version
- Python version
- Error messages and stack traces
- Steps to reproduce
- Expected vs actual behavior

---

*VELIX AI - Your Advanced Voice-Controlled Assistant*