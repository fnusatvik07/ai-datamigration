# 🤖 AI Data Migration

**AI Agent Driven Migration from Snowflake to Google Cloud Storage**

A modern, intelligent file migration platform powered by AI agents, built with React + FastAPI + LangChain.

![AI Data Migration](https://img.shields.io/badge/AI-Data%20Migration-blue?style=for-the-badge&logo=artificial-intelligence)
![React](https://img.shields.io/badge/React-18+-61DAFB?style=flat&logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat&logo=fastapi)
![LangChain](https://img.shields.io/badge/LangChain-1.2+-FF6B35?style=flat)
![Snowflake](https://img.shields.io/badge/Snowflake-Connected-29B5E8?style=flat&logo=snowflake)
![Google Cloud](https://img.shields.io/badge/Google%20Cloud-Storage-4285F4?style=flat&logo=google-cloud)

## 🎯 Overview

AI Data Migration is an intelligent, agent-driven platform that automates the process of transferring files between Snowflake and Google Cloud Storage. Using advanced AI capabilities, it provides natural language interaction, automated file management, and seamless cloud migration.

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Frontend (React)"
        UI["🎨 React UI"]
        Chat["💬 Chat Interface"]
        Upload["📤 File Upload"]
        Manage["📁 File Manager"]
    end
    
    subgraph "Backend (FastAPI)"
        API["🔌 REST API"]
        Agent["🤖 LangChain Agent"]
        Tools["🛠️ Agent Tools"]
    end
    
    subgraph "AI Layer"
        OpenAI["🧠 OpenAI GPT-4"]
        LangChain["⛓️ LangChain Framework"]
    end
    
    subgraph "Storage Layer"
        Snowflake["❄️ Snowflake Stage"]
        Workspace["💾 Agent Workspace"]
        GCS["☁️ Google Cloud Storage"]
    end
    
    UI --> API
    Chat --> Agent
    Upload --> Snowflake
    Manage --> API
    
    Agent --> OpenAI
    Agent --> Tools
    Tools --> Snowflake
    Tools --> Workspace
    Tools --> GCS
    
    API --> Snowflake
    API --> GCS
    
    Snowflake -.->|Download| Workspace
    Workspace -.->|Upload| GCS
    
    style UI fill:#e1f5fe
    style Agent fill:#f3e5f5
    style Snowflake fill:#e8f5e8
    style GCS fill:#fff3e0
```

## 🔄 Data Flow Architecture

### 1. **User Interaction Flow**
```
User Input → React UI → FastAPI → LangChain Agent → AI Tools → Cloud Storage
```

### 2. **File Migration Flow**
```
Snowflake Stage → Agent Workspace → Version Check → Google Cloud Storage
                     ↓
                File Processing
                     ↓
            Automatic Cleanup
```

### 3. **AI Agent Workflow**
```mermaid
sequenceDiagram
    participant U as User
    participant A as AI Agent
    participant S as Snowflake
    participant W as Workspace
    participant G as Google Cloud
    
    U->>A: "Transfer my files"
    A->>S: List available files
    S-->>A: Return file list
    A->>U: Show available files
    U->>A: Select files to transfer
    A->>S: Download selected files
    S-->>W: Files saved to workspace
    A->>W: Process files
    A->>G: Upload with versioning
    W-->>G: Files transferred
    A->>W: Cleanup workspace
    A->>U: Confirm completion
```

## 🚀 Features

### 🤖 **AI-Powered Assistant**
- **Natural Language Interface**: Chat with AI to manage file migrations
- **Intelligent Decision Making**: AI determines optimal migration strategies
- **Contextual Understanding**: Remembers conversation context
- **Proactive Suggestions**: AI suggests next best actions

### 📁 **Advanced File Management**
- **Dual Platform View**: Toggle between Snowflake and Google Cloud files
- **Smart Versioning**: Automatic file versioning for duplicates (`file_v1.ext`)
- **Bulk Operations**: Sync all files with one click
- **Real-time Updates**: Auto-refresh after operations

### 🔧 **Powerful Tools & APIs**
- **RESTful API**: Clean, documented endpoints
- **Agent Tools**: Modular, extensible tool system
- **Error Handling**: Comprehensive error management
- **Security**: Environment-based configuration

## 🛠️ Technology Stack

### **Frontend**
- **React 18+** with TypeScript
- **Tailwind CSS** for modern styling
- **Axios** for API communication
- **Responsive Design** for all devices

### **Backend**
- **FastAPI** for high-performance APIs
- **LangChain 1.2+** for AI agent framework
- **OpenAI GPT-4** for natural language processing
- **Uvicorn** ASGI server

### **Cloud Integrations**
- **Snowflake Connector** for data warehouse operations
- **Google Cloud Storage** client library
- **Environment-based** credential management

### **Development Tools**
- **UV** for Python package management
- **TypeScript** for type safety
- **ESLint** for code quality
- **Git** for version control

## 📋 Prerequisites

- **Python 3.8+**
- **Node.js 16+**
- **UV** package manager
- **Snowflake Account** with configured stage
- **Google Cloud Project** with Storage API enabled
- **OpenAI API Key**

## 🚀 Quick Start

### 1. **Clone Repository**
```bash
git clone <repository-url>
cd agent-migration
```

### 2. **Environment Setup**
```bash
# Copy environment template
cp .env.example .env

# Configure your credentials in .env
OPENAI_API_KEY=your_openai_api_key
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

### 3. **Backend Setup**
```bash
# Install Python dependencies
uv add fastapi uvicorn python-multipart jinja2 aiofiles
uv add langchain langchain-openai openai langgraph
uv add snowflake-connector-python google-cloud-storage python-dotenv

# Start backend server
uv run uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### 4. **Frontend Setup**
```bash
# Install frontend dependencies
cd frontend
npm install

# Start development server
npm start
```

### 5. **Access Application**
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 📚 API Documentation

### **Core Endpoints**

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API status |
| `POST` | `/api/chat` | Chat with AI agent |
| `POST` | `/api/upload-to-snowflake` | Upload files to Snowflake |
| `GET` | `/api/snowflake-files` | List Snowflake files |
| `GET` | `/api/gcs-files` | List Google Cloud files |
| `POST` | `/api/sync-all-files` | Sync all files to GCS |

### **AI Agent Tools**

| Tool | Function | Description |
|------|----------|-------------|
| `list_snowflake_stage_files()` | List Snowflake files | Shows all files in stage |
| `list_gcs_files()` | List GCS files | Shows all files in bucket |
| `download_file_from_snowflake()` | Download from SF | Downloads to workspace |
| `upload_file_to_gcs()` | Upload to GCS | Uploads with versioning |
| `list_workspace_files()` | List workspace | Shows agent workspace |
| `rename_file()` | Rename files | Renames in workspace |
| `read_text_file()` | Read file content | Reads text files |
| `get_file_info()` | File information | Shows file metadata |
| `delete_workspace_file()` | Delete files | Removes from workspace |

## 🎮 Usage Examples

### **Chat Interface**
```
User: "Show me what files I have in Snowflake"
AI: "I found 3 files in your Snowflake stage:
📄 report.pdf (221KB)
📄 data.csv (156KB) 
📄 analysis.docx (89KB)
Which ones would you like to transfer?"

User: "Transfer all files to Google Cloud"
AI: "I'll transfer all 3 files to Google Cloud Storage...
✅ Transferred report.pdf
✅ Transferred data.csv 
✅ Transferred analysis.docx
All files successfully migrated!"
```

### **File Upload**
1. Drag & drop files to upload area
2. Files automatically uploaded to Snowflake stage
3. AI agent notified of new files
4. Ready for migration to Google Cloud

### **Bulk Sync**
1. Click "Sync All to GCS" button
2. AI agent processes all Snowflake files
3. Automatic versioning for duplicates
4. Real-time progress updates

## 🔧 Configuration

### **Snowflake Configuration**
```sql
-- Create stage for file operations
CREATE STAGE agent_stage;

-- Grant permissions
GRANT ALL ON STAGE agent_stage TO ROLE your_role;
```

### **Google Cloud Configuration**
```bash
# Create service account
gcloud iam service-accounts create ai-data-migration

# Grant Storage permissions
gcloud projects add-iam-policy-binding PROJECT_ID \
    --member="serviceAccount:ai-data-migration@PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/storage.admin"

# Download credentials
gcloud iam service-accounts keys create credentials.json \
    --iam-account=ai-data-migration@PROJECT_ID.iam.gserviceaccount.com
```

## 🧪 Development

### **Project Structure**
```
ai-data-migration/
├── 📁 frontend/              # React TypeScript frontend
│   ├── 📁 src/
│   │   ├── 📁 components/    # React components
│   │   └── 📄 App.tsx        # Main application
│   └── 📄 package.json      # Frontend dependencies
├── 📄 app.py                # FastAPI backend
├── 📄 langchain_agent.py     # Original agent (reference)
├── 📁 agent_workspace/      # Agent file workspace
├── 📄 .env                  # Environment variables
├── 📄 pyproject.toml        # Python dependencies
└── 📄 README.md             # This file
```

### **Adding New Features**

1. **New Agent Tool**:
```python
@tool
def my_new_tool(param: str) -> str:
    """Description of what this tool does."""
    # Implementation
    return result

# Add to tools list
tools.append(my_new_tool)
```

2. **New API Endpoint**:
```python
@app.post("/api/my-endpoint")
async def my_endpoint(data: MyModel):
    # Implementation
    return JSONResponse({"status": "success"})
```

3. **New React Component**:
```typescript
const MyComponent: React.FC = () => {
    // Implementation
    return <div>My Component</div>;
};
```

## 🔒 Security

- **Environment Variables**: All credentials stored in `.env`
- **Gitignore**: Sensitive files excluded from version control
- **API Keys**: Secure OpenAI API key management
- **Cloud Credentials**: Service account-based authentication
- **CORS**: Configured for development and production

## 🚀 Deployment

### **Production Build**
```bash
# Build frontend
cd frontend && npm run build

# Install production server
uv add gunicorn

# Start production server
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### **Docker Deployment**
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📊 Monitoring & Analytics

- **File Transfer Metrics**: Track successful/failed transfers
- **Agent Performance**: Monitor AI response times
- **Storage Usage**: Monitor Snowflake and GCS usage
- **User Interactions**: Track chat interface usage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙋‍♂️ Support

For support, please:
1. Check the [API Documentation](http://localhost:8000/docs)
2. Review the [Issues](https://github.com/your-repo/issues) section
3. Contact the development team

## 🎯 Roadmap

- [ ] **Multi-cloud Support**: Azure, AWS integration
- [ ] **Advanced AI Features**: File content analysis
- [ ] **Batch Processing**: Large file handling
- [ ] **Scheduling**: Automated migration schedules
- [ ] **Monitoring Dashboard**: Real-time analytics
- [ ] **Mobile App**: iOS/Android support

---

**Built with ❤️ using FastAPI, React, LangChain, and modern cloud technologies**