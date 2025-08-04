# 🦉 OWL AI Agent - Production Ready

A **production-ready AI agent** built with **Gemini LLM** and integrated **PHP API** and **Google Search** toolkits. This agent can process natural language requests and intelligently use the appropriate tools to provide comprehensive responses.

## ✨ Features

- **🤖 Gemini AI Integration**: Uses Google's Gemma 3 (27B) model - completely free with no limits
- **🔧 PHP API Toolkit**: Generic HTTP methods for interacting with any PHP-based API
- **🔍 Google Search Toolkit**: Real-time web search using Google Custom Search Engine
- **🚀 FastAPI Server**: Production-ready REST API with single `/prompt` endpoint
- **💻 CLI Interface**: Interactive and command-line modes for easy testing
- **📝 Comprehensive Logging**: Structured logging with configurable levels
- **🔒 Environment-based Configuration**: Secure API key management
- **🧪 Postman Collection**: Ready-to-use API testing collection

## 🏗️ Architecture

```
OWL AI Agent
├── 🧠 Gemma 3 LLM (Free, Unlimited)
├── 🔧 PHP API Toolkit
│   ├── GET/POST/PUT/DELETE methods
│   ├── Health monitoring
│   └── Error handling
├── 🔍 Google Search Toolkit
│   ├── Web search capabilities
│   ├── Result parsing & formatting
│   └── Rate limiting support
├── 🚀 FastAPI Server
│   ├── /prompt endpoint
│   ├── CORS support
│   └── Health checks
└── 💻 CLI Interface
    ├── Interactive mode
    ├── Single prompt mode
    └── Server management
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.12+**
- **PHP 8.0+** (for the sample API)
- **Google API Keys** (Gemini & Custom Search)

### 1. Clone and Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd ai-agent

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file and configure your API keys:

```bash
cp .env.example .env
```

Edit `.env` with your API keys:

```env
# Gemini API Key (Get from: https://ai.google.dev/)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemma-3-27b-it

# Google Custom Search (Get from: https://programmablesearchengine.google.com/)
GOOGLE_CSE_ID=your_google_cse_id_here
GOOGLE_API_KEY=your_google_api_key_here

# PHP API Configuration
PHP_API_BASE_URL=http://localhost:8080
```

### 3. Start the PHP API

Start the sample PHP API server:

```bash
# Navigate to your PHP API directory
cd /path/to/your/php/api

# Start PHP built-in server
php -S localhost:8080
```

The PHP API should be accessible at `http://localhost:8080/`

### 4. Test the OWL AI Agent

#### Option A: CLI Interface

```bash
# Interactive mode
python cli.py prompt -i

# Single prompt
python cli.py prompt -m "Check the PHP API system status"

# Start FastAPI server
python cli.py serve --port 8001
```

#### Option B: FastAPI Server

```bash
# Start the server
python cli.py serve --port 8001

# Test with curl
curl -X POST "http://localhost:8001/prompt" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is the capital of France?"}'
```

## 🧪 Testing with Postman

### Import the Collection

1. **Open Postman**
2. **Click "Import"**
3. **Select** `OWL_AI_Agent_API.postman_collection.json`
4. **Import** the collection

### Collection Structure

The Postman collection includes:

#### 🦉 **OWL AI Agent Endpoints**
- **Root - Get API Info**: Basic API information
- **Simple Question**: Test without tools (e.g., "What is 2+2?")
- **PHP API System Status**: Test PHP toolkit
- **Get PHP API Users**: Test user retrieval
- **Create New User**: Test user creation
- **Google Search - FastAPI Tutorial**: Test search toolkit
- **Google Search - AI Frameworks**: Test search with different query
- **Complex Request**: Test multiple tools in one request

#### 🔧 **PHP API Direct Testing**
- **PHP API - Root Info**: Direct API information
- **PHP API - System Status**: Direct system status
- **PHP API - Get All Users**: Direct user retrieval
- **PHP API - Create User**: Direct user creation
- **PHP API - Get User by ID**: Direct user lookup
- **PHP API - Search Users**: Direct user search

### Environment Variables

The collection uses these variables:
- `baseUrl`: `http://localhost:8001`
- `phpApiUrl`: `http://localhost:8080`

### Running Tests

1. **Start both servers** (PHP API and OWL AI Agent)
2. **Run the collection** or individual requests
3. **Check the test results** in the Postman test runner

Each request includes automatic tests that verify:
- ✅ Response status (200 OK)
- ✅ Response time (< 30 seconds)
- ✅ Required response fields
- ✅ Success status

## 📋 Example Requests

### Simple Questions (No Tools)
```json
{
  "prompt": "What is 2 + 2?"
}
```

### PHP API Integration
```json
{
  "prompt": "Check the PHP API system status using the /system/status endpoint"
}
```

```json
{
  "prompt": "Create a new user in the PHP API with name 'John Doe' and email 'john@example.com'"  
}
```

### Google Search Integration
```json
{
  "prompt": "Search Google for 'FastAPI Python tutorial' and give me the top 3 results"
}
```

### Complex Multi-Tool Requests
```json
{
  "prompt": "First check the PHP API system status, then search Google for 'Python web development best practices'"
}
```

## 🛠️ Available Tools

The OWL AI Agent has access to these tools:

### 🔧 PHP API Toolkit
- **`php_api_get(endpoint, params=None)`** - GET requests
- **`php_api_post(endpoint, data=None)`** - POST requests  
- **Health monitoring and error handling**

### 🔍 Google Search Toolkit
- **`google_search(query, num_results=5)`** - Web search
- **Structured result parsing with titles, links, snippets**
- **Automatic result formatting and summarization**

## 📊 API Response Format

### OWL AI Agent Response
```json
{
  "response": "The helpful response from the AI agent",
  "success": true,
  "error": null
}
```

### PHP API Response
```json
{
  "success": true,
  "data": { ... },
  "message": "Operation completed successfully"
}
```

## 🚦 Server Management

### Start Servers

```bash
# Start PHP API (Terminal 1)
cd /path/to/php/api
php -S localhost:8080 simple_api.php

# Start OWL AI Agent (Terminal 2) 
cd /path/to/ai-agent
source .venv/bin/activate
python cli.py serve --port 8001
```

### Health Checks

```bash
# Check PHP API
curl http://localhost:8080/

# Check OWL AI Agent
curl http://localhost:8001/
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | Required |
| `GEMINI_MODEL` | Gemini model to use | `gemma-3-27b-it` |
| `GOOGLE_CSE_ID` | Google Custom Search Engine ID | Required |
| `GOOGLE_API_KEY` | Google API key for search | Required |
| `PHP_API_BASE_URL` | Base URL for PHP API | `http://localhost:8080` |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `8000` |
| `DEBUG` | Debug mode | `False` |
| `LOG_LEVEL` | Logging level | `INFO` |

### Gemini Models

You can use different Gemini models by updating `GEMINI_MODEL`:

- **`gemma-3-27b-it`** - Free, unlimited (recommended)
- **`gemma-3n-e4b-it`** - Free, mobile-optimized
- **`gemini-1.5-flash`** - Fast, but has quotas
- **`gemini-1.5-pro`** - Advanced, but has quotas

## 🐛 Troubleshooting

### Common Issues

#### 1. **Connection Refused (PHP API)**
```
Error: HTTPConnectionPool(host='localhost', port=8080): Max retries exceeded
```
**Solution**: Make sure the PHP API server is running on port 8080

#### 2. **Gemini API Quota Exceeded**
```
Error: 429 You exceeded your current quota
```
**Solution**: Switch to Gemma 3 model (unlimited free tier):
```env
GEMINI_MODEL=gemma-3-27b-it
```

#### 3. **Google Search Not Working**
```
Error: Google Search API error
```
**Solution**: Check your Google API key and CSE ID configuration

#### 4. **Import Errors**
```
ImportError: cannot import name 'X'
```
**Solution**: Reinstall dependencies:
```bash
pip install -r requirements.txt
```

### Debug Mode

Enable debug mode for detailed logging:

```env
DEBUG=True
LOG_LEVEL=DEBUG
```

## 📁 Project Structure

```
ai-agent/
├── 📄 README.md                                    # This file
├── 📦 requirements.txt                             # Python dependencies  
├── ⚙️ pyproject.toml                              # Package configuration
├── 🔧 .env                                        # Environment variables
├── 🔧 .env.example                                # Environment template
├── 🗂️ cli.py                                      # CLI interface
├── 📋 OWL_AI_Agent_API.postman_collection.json   # Postman collection
├── 📁 src/
│   ├── 🤖 agents/
│   │   └── owl_agent.py                           # Main AI agent
│   ├── 🌐 api/  
│   │   └── server.py                              # FastAPI server
│   ├── 🔧 toolkits/
│   │   ├── php_api_toolkit.py                     # PHP API integration
│   │   └── google_search_toolkit.py               # Google Search integration
│   ├── ⚙️ config.py                               # Configuration management
│   └── 📝 logging_config.py                      # Logging setup
└── 📁 logs/                                       # Application logs
```

## 🤝 Contributing

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Commit changes**: `git commit -m 'Add amazing feature'`
4. **Push to branch**: `git push origin feature/amazing-feature`
5. **Open a Pull Request**

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Gemini API** for the free AI models
- **Google Custom Search** for web search capabilities
- **FastAPI** for the excellent web framework
- **CAMEL-AI** for inspiration from the OWL framework

---

## 📞 Support

If you encounter any issues or have questions:

1. **Check the troubleshooting section** above
2. **Review the Postman collection** for working examples  
3. **Enable debug logging** for detailed error information
4. **Open an issue** on GitHub with detailed information

---

**Made with ❤️ for the AI community**
