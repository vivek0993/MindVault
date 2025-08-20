from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException, Query
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import asyncio
import PyPDF2
import io
from emergentintegrations.llm.chat import LlmChat, UserMessage
import json

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Initialize Claude chat
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')

def get_claude_chat(session_id: str = "memory-system"):
    """Get Claude chat instance"""
    return LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=session_id,
        system_message="You are an AI assistant for a personal memory system. Help users search, summarize, and understand their uploaded documents and notes. Always provide context and cite sources when answering questions."
    ).with_model("anthropic", "claude-3-7-sonnet-20250219")

# Define Models
class Memory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    content: str
    content_type: str  # "text", "pdf", "note"
    file_name: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    summary: Optional[str] = None
    embeddings: Optional[Dict[str, Any]] = None

class MemoryCreate(BaseModel):
    title: str
    content: str
    content_type: str = "text"
    tags: List[str] = Field(default_factory=list)

class SearchQuery(BaseModel):
    query: str
    limit: int = 10

class ChatMessage(BaseModel):
    message: str
    context_memory_ids: List[str] = Field(default_factory=list)

class ChatResponse(BaseModel):
    response: str
    sources: List[Dict[str, Any]] = Field(default_factory=list)

# Helper functions
def prepare_for_mongo(data):
    """Prepare data for MongoDB storage"""
    if isinstance(data.get('created_at'), datetime):
        data['created_at'] = data['created_at'].isoformat()
    if isinstance(data.get('updated_at'), datetime):
        data['updated_at'] = data['updated_at'].isoformat()
    return data

def parse_from_mongo(item):
    """Parse data from MongoDB"""
    if isinstance(item.get('created_at'), str):
        item['created_at'] = datetime.fromisoformat(item['created_at'])
    if isinstance(item.get('updated_at'), str):
        item['updated_at'] = datetime.fromisoformat(item['updated_at'])
    return item

async def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file"""
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error extracting PDF text: {str(e)}")

async def generate_summary(content: str) -> str:
    """Generate AI summary of content"""
    try:
        chat = get_claude_chat("summary-generator")
        user_message = UserMessage(
            text=f"Please provide a concise summary (2-3 sentences) of the following content:\n\n{content[:2000]}..."
        )
        response = await chat.send_message(user_message)
        return response
    except Exception as e:
        return f"Summary generation failed: {str(e)}"

async def search_memories_ai(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """AI-powered semantic search through memories"""
    try:
        # Get all memories for now (in production, use vector search)
        memories = await db.memories.find().to_list(1000)
        
        # Use Claude to find relevant memories
        memory_contexts = []
        for memory in memories:
            memory_contexts.append({
                "id": memory["id"],
                "title": memory["title"],
                "content": memory["content"][:500],  # Truncate for context
                "created_at": memory["created_at"]
            })
        
        chat = get_claude_chat("search-engine")
        search_prompt = f"""
        Based on the user query: "{query}"
        
        Find the most relevant memories from this list and rank them by relevance.
        Return ONLY a JSON array of memory IDs in order of relevance (most relevant first).
        Limit to {limit} results.
        
        Available memories:
        {json.dumps(memory_contexts, indent=2)}
        
        Return format: ["memory-id-1", "memory-id-2", ...]
        """
        
        user_message = UserMessage(text=search_prompt)
        response = await chat.send_message(user_message)
        
        # Parse the response to get memory IDs
        try:
            relevant_ids = json.loads(response)
            if not isinstance(relevant_ids, list):
                relevant_ids = []
        except:
            relevant_ids = []
        
        # Return memories in the order specified by AI
        results = []
        for memory_id in relevant_ids:
            memory = next((m for m in memories if m["id"] == memory_id), None)
            if memory:
                results.append(parse_from_mongo(memory))
        
        return results
    except Exception as e:
        # Fallback to simple text search
        memories = await db.memories.find({
            "$or": [
                {"title": {"$regex": query, "$options": "i"}},
                {"content": {"$regex": query, "$options": "i"}}
            ]
        }).limit(limit).to_list(limit)
        return [parse_from_mongo(memory) for memory in memories]

# API Routes
@api_router.get("/")
async def root():
    return {"message": "AI Personal Memory System - Ready!"}

@api_router.post("/upload", response_model=Memory)
async def upload_document(file: UploadFile = File(...), title: Optional[str] = None):
    """Upload and process a document"""
    try:
        # Read file content
        content_bytes = await file.read()
        
        # Determine content type and extract text
        if file.content_type == "application/pdf":
            content = await extract_text_from_pdf(content_bytes)
            content_type = "pdf"
        elif file.content_type.startswith("text/"):
            content = content_bytes.decode('utf-8')
            content_type = "text"
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type. Only text and PDF files are supported.")
        
        # Generate title if not provided
        if not title:
            title = file.filename or f"Document uploaded on {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        # Generate AI summary
        summary = await generate_summary(content)
        
        # Create memory object
        memory = Memory(
            title=title,
            content=content,
            content_type=content_type,
            file_name=file.filename,
            summary=summary
        )
        
        # Store in database
        memory_dict = prepare_for_mongo(memory.dict())
        await db.memories.insert_one(memory_dict)
        
        return memory
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@api_router.post("/memories", response_model=Memory)
async def create_memory(memory_data: MemoryCreate):
    """Create a new text memory/note"""
    try:
        # Generate AI summary
        summary = await generate_summary(memory_data.content)
        
        memory = Memory(
            title=memory_data.title,
            content=memory_data.content,
            content_type=memory_data.content_type,
            tags=memory_data.tags,
            summary=summary
        )
        
        memory_dict = prepare_for_mongo(memory.dict())
        await db.memories.insert_one(memory_dict)
        
        return memory
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Memory creation failed: {str(e)}")

@api_router.get("/memories", response_model=List[Memory])
async def get_memories(limit: int = Query(50, ge=1, le=100)):
    """Get all memories, sorted by creation date"""
    try:
        memories = await db.memories.find().sort("created_at", -1).limit(limit).to_list(limit)
        return [Memory(**parse_from_mongo(memory)) for memory in memories]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch memories: {str(e)}")

@api_router.post("/search", response_model=List[Memory])
async def search_memories(search_query: SearchQuery):
    """AI-powered semantic search through memories"""
    try:
        results = await search_memories_ai(search_query.query, search_query.limit)
        return [Memory(**result) for result in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@api_router.post("/chat", response_model=ChatResponse)
async def chat_with_memories(chat_message: ChatMessage):
    """Chat with AI about your memories"""
    try:
        # If specific memory IDs provided, use those; otherwise search for relevant memories
        relevant_memories = []
        
        if chat_message.context_memory_ids:
            # Get specific memories
            for memory_id in chat_message.context_memory_ids:
                memory = await db.memories.find_one({"id": memory_id})
                if memory:
                    relevant_memories.append(parse_from_mongo(memory))
        else:
            # Search for relevant memories
            search_results = await search_memories_ai(chat_message.message, 5)
            relevant_memories = search_results
        
        # Prepare context for Claude
        context = "\n\n".join([
            f"Memory: {mem['title']}\nContent: {mem['content'][:1000]}...\nCreated: {mem['created_at']}"
            for mem in relevant_memories
        ])
        
        chat = get_claude_chat("memory-chat")
        chat_prompt = f"""
        User question: {chat_message.message}
        
        Relevant memories from the user's personal collection:
        {context}
        
        Please answer the user's question based on their memories. Always cite which memories you're referencing.
        If no relevant memories are found, let the user know and offer to help in other ways.
        """
        
        user_message = UserMessage(text=chat_prompt)
        response = await chat.send_message(user_message)
        
        # Prepare sources
        sources = [
            {
                "id": mem["id"],
                "title": mem["title"],
                "created_at": mem["created_at"],
                "summary": mem.get("summary", "")
            }
            for mem in relevant_memories
        ]
        
        return ChatResponse(response=response, sources=sources)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")

@api_router.delete("/memories/{memory_id}")
async def delete_memory(memory_id: str):
    """Delete a memory"""
    try:
        result = await db.memories.delete_one({"id": memory_id})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Memory not found")
        return {"message": "Memory deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Deletion failed: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()