# AI-Data Migration (Snowflake to Google Cloud)

A modern React + FastAPI application for intelligent file migration from Snowflake to Google Cloud Storage, powered by AI agents.

## 🚀 Features

- **🤖 AI-Powered Assistant**: Chat with an intelligent agent that helps migrate your data
- **📤 File Upload**: Upload files directly to Snowflake through the web interface  
- **📁 File Management**: View and manage files in your Snowflake stage
- **🔄 Automated Migration**: AI agent handles the complete migration workflow
- **💬 ChatGPT-like Interface**: Intuitive chat interface for natural interaction
- **⚡ Real-time Updates**: Live status updates during file operations

## 🏗️ Architecture

### Backend (FastAPI)
- `/api/chat` - Chat with AI agent
- `/api/upload-to-snowflake` - Upload files to Snowflake stage
- `/api/snowflake-files` - List files in Snowflake stage

### Frontend (React + TypeScript)
- **Chat Interface**: Interactive AI assistant
- **File Upload**: Drag & drop file upload to Snowflake
- **File Manager**: View and manage Snowflake files

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- Snowflake account with stage configured
- Google Cloud Storage bucket
- OpenAI API key

### 1. Backend Setup
```bash
# Install Python dependencies
pip install fastapi uvicorn python-multipart jinja2 aiofiles
pip install langchain langchain-openai openai langgraph
pip install snowflake-connector-python google-cloud-storage python-dotenv

# Configure environment variables in .env
OPENAI_API_KEY=your_openai_key_here
SF_USER=your_snowflake_user
SF_PASSWORD=your_snowflake_password  
SF_ACCOUNT=your_account.region
SF_WAREHOUSE=your_warehouse
SF_DATABASE=your_database
SF_SCHEMA=your_schema
SF_STAGE=your_stage
GCP_BUCKET_NAME=your_gcs_bucket
GOOGLE_APPLICATION_CREDENTIALS=path/to/gcp/credentials.json
```

### 2. Frontend Setup  
```bash
# Install frontend dependencies
cd frontend
npm install
```

### 3. Run Application
```bash
# Run both frontend and backend simultaneously
npm run dev

# Or run separately:
# Backend: python app.py
# Frontend: cd frontend && npm start
```

### 4. Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 📱 Usage

### 1. Upload Files
- Go to "Upload Files" tab
- Drag & drop or select files to upload to Snowflake stage

### 2. Chat with AI Assistant  
- Go to "AI Assistant" tab
- Ask the AI to help migrate your files:
  - "Show me files in Snowflake"
  - "Transfer all files to Google Cloud"  
  - "Move [filename] from Snowflake to GCS"

### 3. Manage Files
- Go to "Manage Files" tab  
- View all files in your Snowflake stage
- Click "Transfer to GCS" for quick migration

## 🎯 AI Agent Capabilities

The AI agent can:
- ✅ List files in Snowflake stage
- ✅ Download files from Snowflake to workspace
- ✅ Upload files to Google Cloud Storage
- ✅ Rename and manage files in workspace  
- ✅ Provide real-time status updates
- ✅ Handle multiple file operations
- ✅ Give intelligent recommendations

## 🔧 Development

### Project Structure
```
├── app.py                 # FastAPI backend
├── langchain_agent.py     # Original agent (for reference)
├── frontend/              # React TypeScript frontend
│   ├── src/
│   │   ├── components/    # React components
│   │   │   ├── Header.tsx
│   │   │   ├── ChatInterface.tsx
│   │   │   ├── FileUpload.tsx
│   │   │   └── FileList.tsx
│   │   └── App.tsx
│   └── package.json
├── .env                   # Environment variables
└── README.md
```

### Adding New Features
1. **Backend**: Add new endpoints in `app.py`
2. **Frontend**: Create new components in `src/components/`
3. **Agent**: Modify agent tools and prompts in `app.py`

## 🚀 Deployment

### Production Build
```bash
# Build frontend for production
cd frontend && npm run build

# Serve with production ASGI server
pip install gunicorn
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Docker Deployment
```dockerfile
# Dockerfile example
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🛡️ Security Notes

- Environment variables contain sensitive credentials
- Use HTTPS in production
- Implement proper authentication/authorization
- Validate file uploads and sizes
- Rate limit API endpoints

## 🎨 UI Features

- **Modern Design**: Clean, professional interface
- **Responsive**: Works on desktop and mobile
- **Dark/Light Mode**: Automatic theme detection
- **Real-time Chat**: WebSocket-style messaging
- **File Progress**: Upload progress indicators
- **Status Alerts**: Success/error notifications

## 📞 Support

For issues or questions:
1. Check the FastAPI docs at `/docs`
2. Review agent logs for debugging
3. Verify Snowflake and GCS connectivity
4. Ensure all environment variables are set

---

Built with ❤️ using FastAPI, React, LangChain, and modern web technologies.