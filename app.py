from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio
import os
from pathlib import Path
import shutil
from typing import List, Optional
import uuid

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langchain.messages import HumanMessage

import snowflake.connector
from google.cloud import storage

load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="AI-Data Migration (Snowflake to Google Cloud)",
    description="Intelligent file migration service with AI agent",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup static files
# app.mount("/static", StaticFiles(directory="static"), name="static")
# templates = Jinja2Templates(directory="templates")

# Initialize LLM
llm = ChatOpenAI(
    model="gpt-4",
    openai_api_key=os.environ["OPENAI_API_KEY"],
    temperature=0
)

# Workspace directory for file operations
WORKSPACE_DIR = Path("./agent_workspace")
WORKSPACE_DIR.mkdir(exist_ok=True)

# Request models
class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None

class FileTransferRequest(BaseModel):
    filename: str
    action: str  # "download", "upload", "delete"

# Store active sessions
sessions = {}

# Tools (same as before but async where needed)
@tool
def list_snowflake_stage_files() -> str:
    """List all files available in the Snowflake stage."""
    try:
        conn = snowflake.connector.connect(
            user=os.environ["SF_USER"],
            password=os.environ["SF_PASSWORD"],
            account=os.environ["SF_ACCOUNT"],
            warehouse=os.environ["SF_WAREHOUSE"],
            database=os.environ["SF_DATABASE"],
            schema=os.environ["SF_SCHEMA"],
        )
        
        stage = os.environ["SF_STAGE"]
        cur = conn.cursor()
        
        # List files in stage
        cur.execute(f"LIST @{stage}")
        result = cur.fetchall()
        
        cur.close()
        conn.close()
        
        if not result:
            return "No files found in Snowflake stage"
        
        file_list = []
        for row in result:
            # Snowflake LIST returns: name, size, md5, last_modified
            filename = row[0].split('/')[-1]  # Get just the filename
            size_bytes = row[1]
            file_list.append(f"📄 {filename} ({size_bytes} bytes)")
        
        return "Files available in Snowflake stage:\n" + "\n".join(file_list)
        
    except Exception as e:
        return f"❌ Error listing Snowflake stage files: {str(e)}"

@tool
def list_workspace_files() -> str:
    """List all files in the agent workspace directory."""
    files = list(WORKSPACE_DIR.glob("*"))
    if not files:
        return "No files found in workspace"
    
    file_list = []
    for f in files:
        if f.is_file():
            size = f.stat().st_size
            file_list.append(f"{f.name} ({size} bytes)")
    
    return "Files in workspace:\n" + "\n".join(file_list)

@tool
def download_file_from_snowflake(filename: str) -> str:
    """Download a file from Snowflake stage to the workspace."""
    try:
        conn = snowflake.connector.connect(
            user=os.environ["SF_USER"],
            password=os.environ["SF_PASSWORD"],
            account=os.environ["SF_ACCOUNT"],
            warehouse=os.environ["SF_WAREHOUSE"],
            database=os.environ["SF_DATABASE"],
            schema=os.environ["SF_SCHEMA"],
        )
        
        stage = os.environ["SF_STAGE"]
        cur = conn.cursor()
        
        # Download to workspace
        cur.execute(f"GET @{stage}/{filename} file://{WORKSPACE_DIR.as_posix()}")
        result = cur.fetchall()
        
        cur.close()
        conn.close()
        
        # Find the downloaded file (Snowflake may create nested folders)
        matches = list(WORKSPACE_DIR.rglob(filename))
        if matches:
            # Move to workspace root if in nested folder
            source_file = matches[0]
            target_file = WORKSPACE_DIR / filename
            if source_file != target_file:
                shutil.move(str(source_file), str(target_file))
            
            return f"✅ Downloaded {filename} to workspace ({target_file.stat().st_size} bytes)"
        else:
            return f"❌ Failed to find {filename} after download"
            
    except Exception as e:
        return f"❌ Error downloading from Snowflake: {str(e)}"

@tool
def upload_file_to_gcs(filename: str) -> str:
    """Upload a file from workspace to Google Cloud Storage."""
    file_path = WORKSPACE_DIR / filename
    
    if not file_path.exists():
        return f"❌ File {filename} not found in workspace"
    
    try:
        bucket_name = os.environ["GCP_BUCKET_NAME"]
        client = storage.Client()
        bucket = client.bucket(bucket_name)
        
        # Check if file already exists and add version if needed
        base_name, ext = os.path.splitext(filename)
        final_filename = filename
        version = 1
        
        while bucket.blob(final_filename).exists():
            final_filename = f"{base_name}_v{version}{ext}"
            version += 1
        
        blob = bucket.blob(final_filename)
        with open(file_path, "rb") as f:
            blob.upload_from_file(f)
        
        if final_filename != filename:
            return f"✅ Uploaded {filename} as {final_filename} to GCS: gs://{bucket_name}/{final_filename} (versioned)"
        else:
            return f"✅ Uploaded {filename} to GCS: gs://{bucket_name}/{final_filename}"
    except Exception as e:
        return f"❌ Error uploading to GCS: {str(e)}"

@tool
def rename_file(old_name: str, new_name: str) -> str:
    """Rename a file in the workspace."""
    old_path = WORKSPACE_DIR / old_name
    new_path = WORKSPACE_DIR / new_name
    
    if not old_path.exists():
        return f"❌ File {old_name} not found in workspace"
    
    if new_path.exists():
        return f"❌ File {new_name} already exists in workspace"
    
    try:
        old_path.rename(new_path)
        return f"✅ Renamed {old_name} to {new_name}"
    except Exception as e:
        return f"❌ Error renaming file: {str(e)}"

@tool
def read_text_file(filename: str) -> str:
    """Read the contents of a text file in the workspace."""
    file_path = WORKSPACE_DIR / filename
    
    if not file_path.exists():
        return f"❌ File {filename} not found in workspace"
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Truncate if too long
        if len(content) > 2000:
            content = content[:2000] + "\n... (truncated)"
        
        return f"Content of {filename}:\n{content}"
    except Exception as e:
        return f"❌ Error reading file: {str(e)}"

@tool
def get_file_info(filename: str) -> str:
    """Get information about a file in the workspace."""
    file_path = WORKSPACE_DIR / filename
    
    if not file_path.exists():
        return f"❌ File {filename} not found in workspace"
    
    stat = file_path.stat()
    return f"File: {filename}\nSize: {stat.st_size} bytes\nModified: {stat.st_mtime}"

@tool
def delete_workspace_file(filename: str) -> str:
    """Delete a file from the workspace."""
    file_path = WORKSPACE_DIR / filename
    
    if not file_path.exists():
        return f"❌ File {filename} not found in workspace"
    
    try:
        file_path.unlink()
        return f"✅ Deleted {filename} from workspace"
    except Exception as e:
        return f"❌ Error deleting file: {str(e)}"

@tool
def list_gcs_files() -> str:
    """List all files in Google Cloud Storage bucket."""
    try:
        bucket_name = os.environ["GCP_BUCKET_NAME"]
        client = storage.Client()
        bucket = client.bucket(bucket_name)
        
        blobs = list(bucket.list_blobs())
        
        if not blobs:
            return "No files found in Google Cloud Storage bucket"
        
        file_list = []
        for blob in blobs:
            size_mb = blob.size / (1024 * 1024) if blob.size > 1024 * 1024 else blob.size
            size_unit = "MB" if blob.size > 1024 * 1024 else "bytes"
            file_list.append(f"☁️ {blob.name} ({size_mb:.2f} {size_unit})")
        
        return "Files in Google Cloud Storage:\n" + "\n".join(file_list)
        
    except Exception as e:
        return f"❌ Error listing GCS files: {str(e)}"

# Define tools
tools = [
    list_snowflake_stage_files,
    list_workspace_files,
    list_gcs_files,
    download_file_from_snowflake,
    rename_file,
    read_text_file,
    get_file_info,
    upload_file_to_gcs,
    delete_workspace_file
]

# Create agent using modern LangChain approach
system_prompt = """You are a proactive file management agent that helps users transfer files from Snowflake to Google Cloud Storage.

Your capabilities:
1. List files available in Snowflake stage 
2. Download files from Snowflake stage to your workspace
3. List, rename, read, and get info about files in workspace
4. Upload files from workspace to Google Cloud Storage
5. Delete files from workspace

IMPORTANT BEHAVIOR:
- When a user mentions uploading files to Snowflake or wants to move files, ALWAYS start by listing the Snowflake stage files using list_snowflake_stage_files()
- Show the user what files are available and ask which ones they want to transfer
- Be proactive - don't ask for filenames if you can list them first
- For each file transfer: Download → Confirm → Upload to GCS → Confirm
- Always use your tools to perform actions rather than just providing instructions
- Be conversational and friendly in your responses
- Provide clear status updates with emojis for better UX

Example workflow:
1. User: "I want to move files from Snowflake to Google Cloud"
2. You: Use list_snowflake_stage_files() to show available files
3. You: "I found these files in your Snowflake stage: [list]. Which ones would you like to transfer to Google Cloud?"
4. User specifies files
5. You: Download, then upload each file, providing status updates

Be helpful, proactive, and always use your available tools."""

# Create the agent graph
agent_graph = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt
)

async def run_agent(user_input: str, session_id: str = None):
    """Run the agent with user input."""
    try:
        messages = [HumanMessage(content=user_input)]
        result = agent_graph.invoke({"messages": messages})
        
        # Extract the final message from the agent
        if result and "messages" in result:
            final_message = result["messages"][-1]
            if hasattr(final_message, 'content'):
                return final_message.content
            else:
                return str(final_message)
        else:
            return "No response from agent"
    except Exception as e:
        return f"Error running agent: {str(e)}"

# API Routes
@app.get("/")
async def root():
    """API root endpoint."""
    return {"message": "AI-Data Migration API", "status": "running"}

@app.post("/api/chat")
async def chat_endpoint(message: ChatMessage):
    """Handle chat messages from the frontend."""
    try:
        # Generate session ID if not provided
        if not message.session_id:
            message.session_id = str(uuid.uuid4())
        
        # Run the agent
        response = await run_agent(message.message, message.session_id)
        
        return JSONResponse({
            "response": response,
            "session_id": message.session_id,
            "status": "success"
        })
    
    except Exception as e:
        return JSONResponse({
            "error": str(e),
            "status": "error"
        }, status_code=500)

@app.post("/api/upload-to-snowflake")
async def upload_to_snowflake(file: UploadFile = File(...)):
    """Upload a file to Snowflake stage."""
    try:
        # Save uploaded file temporarily
        temp_path = WORKSPACE_DIR / file.filename
        
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Upload to Snowflake
        conn = snowflake.connector.connect(
            user=os.environ["SF_USER"],
            password=os.environ["SF_PASSWORD"],
            account=os.environ["SF_ACCOUNT"],
            warehouse=os.environ["SF_WAREHOUSE"],
            database=os.environ["SF_DATABASE"],
            schema=os.environ["SF_SCHEMA"],
        )

        cur = conn.cursor()
        put_sql = f"""
        PUT file://{temp_path.as_posix()}
        @{os.environ['SF_STAGE']}
        AUTO_COMPRESS=FALSE
        """
        cur.execute(put_sql)
        result = cur.fetchall()
        
        cur.close()
        conn.close()
        
        # Clean up temp file
        temp_path.unlink()
        
        return JSONResponse({
            "message": f"✅ Successfully uploaded {file.filename} to Snowflake",
            "filename": file.filename,
            "status": "success"
        })
        
    except Exception as e:
        return JSONResponse({
            "error": f"Failed to upload to Snowflake: {str(e)}",
            "status": "error"
        }, status_code=500)

@app.get("/api/gcs-files")
async def get_gcs_files():
    """Get list of files in Google Cloud Storage bucket."""
    try:
        bucket_name = os.environ["GCP_BUCKET_NAME"]
        client = storage.Client()
        bucket = client.bucket(bucket_name)
        
        blobs = bucket.list_blobs()
        
        files = []
        for blob in blobs:
            files.append({
                "name": blob.name,
                "size": blob.size,
                "formatted_size": f"{blob.size} bytes"
            })
        
        return JSONResponse({
            "files": files,
            "status": "success"
        })
        
    except Exception as e:
        return JSONResponse({
            "error": str(e),
            "status": "error"
        }, status_code=500)

@app.post("/api/sync-all-files")
async def sync_all_files():
    """Sync all files from Snowflake to Google Cloud Storage."""
    try:
        # Get all files from Snowflake
        conn = snowflake.connector.connect(
            user=os.environ["SF_USER"],
            password=os.environ["SF_PASSWORD"],
            account=os.environ["SF_ACCOUNT"],
            warehouse=os.environ["SF_WAREHOUSE"],
            database=os.environ["SF_DATABASE"],
            schema=os.environ["SF_SCHEMA"],
        )
        
        stage = os.environ["SF_STAGE"]
        cur = conn.cursor()
        
        cur.execute(f"LIST @{stage}")
        result = cur.fetchall()
        
        cur.close()
        conn.close()
        
        synced_files = []
        errors = []
        
        for row in result:
            filename = row[0].split('/')[-1]
            
            try:
                # Download from Snowflake
                conn = snowflake.connector.connect(
                    user=os.environ["SF_USER"],
                    password=os.environ["SF_PASSWORD"],
                    account=os.environ["SF_ACCOUNT"],
                    warehouse=os.environ["SF_WAREHOUSE"],
                    database=os.environ["SF_DATABASE"],
                    schema=os.environ["SF_SCHEMA"],
                )
                
                cur = conn.cursor()
                cur.execute(f"GET @{stage}/{filename} file://{WORKSPACE_DIR.as_posix()}")
                cur.close()
                conn.close()
                
                # Find and move downloaded file
                matches = list(WORKSPACE_DIR.rglob(filename))
                if matches:
                    source_file = matches[0]
                    target_file = WORKSPACE_DIR / filename
                    if source_file != target_file:
                        source_file.rename(target_file)
                    
                    # Upload to GCS with versioning
                    bucket_name = os.environ["GCP_BUCKET_NAME"]
                    client = storage.Client()
                    bucket = client.bucket(bucket_name)
                    
                    base_name, ext = os.path.splitext(filename)
                    final_filename = filename
                    version = 1
                    
                    while bucket.blob(final_filename).exists():
                        final_filename = f"{base_name}_v{version}{ext}"
                        version += 1
                    
                    blob = bucket.blob(final_filename)
                    with open(target_file, "rb") as f:
                        blob.upload_from_file(f)
                    
                    synced_files.append({
                        "original": filename,
                        "uploaded_as": final_filename,
                        "versioned": final_filename != filename
                    })
                    
                    # Clean up workspace
                    target_file.unlink()
                    
            except Exception as file_error:
                errors.append({
                    "filename": filename,
                    "error": str(file_error)
                })
        
        return JSONResponse({
            "synced_files": synced_files,
            "errors": errors,
            "total_synced": len(synced_files),
            "total_errors": len(errors),
            "status": "success"
        })
        
    except Exception as e:
        return JSONResponse({
            "error": str(e),
            "status": "error"
        }, status_code=500)

@app.get("/api/snowflake-files")
async def get_snowflake_files():
    """Get list of files in Snowflake stage."""
    try:
        conn = snowflake.connector.connect(
            user=os.environ["SF_USER"],
            password=os.environ["SF_PASSWORD"],
            account=os.environ["SF_ACCOUNT"],
            warehouse=os.environ["SF_WAREHOUSE"],
            database=os.environ["SF_DATABASE"],
            schema=os.environ["SF_SCHEMA"],
        )
        
        stage = os.environ["SF_STAGE"]
        cur = conn.cursor()
        
        cur.execute(f"LIST @{stage}")
        result = cur.fetchall()
        
        cur.close()
        conn.close()
        
        files = []
        for row in result:
            filename = row[0].split('/')[-1]
            size_bytes = row[1]
            files.append({
                "name": filename,
                "size": size_bytes,
                "formatted_size": f"{size_bytes} bytes"
            })
        
        return JSONResponse({
            "files": files,
            "status": "success"
        })
        
    except Exception as e:
        return JSONResponse({
            "error": str(e),
            "status": "error"
        }, status_code=500)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)