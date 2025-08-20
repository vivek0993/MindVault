# MindVault - AI Personal Memory System

Your AI-powered personal memory system. Upload, search, and chat with your documents and notes using Claude AI.

## 🎯 Features

- **Universal Search**: Natural language search through your memories
- **Document Upload**: Support for text files and PDFs with automatic processing
- **AI Chat**: Contextual conversations about your uploaded content
- **Smart Summaries**: AI-generated summaries for every document
- **Timeline View**: Chronological organization of your memories
- **Privacy-First**: Secure storage with end-to-end processing

## 🏗️ Tech Stack

- **Frontend**: React 19, Tailwind CSS, shadcn/ui components
- **Backend**: FastAPI, Python 3.11+
- **Database**: MongoDB
- **AI**: Claude-3-7-sonnet via emergentintegrations
- **Deployment**: Docker, Kubernetes ready

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- MongoDB running locally or connection string
- Emergent LLM Key or Anthropic API key

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables in `backend/.env`:
```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="mindvault_db"
CORS_ORIGINS="*"
EMERGENT_LLM_KEY=your-emergent-key-here
# OR use your own Anthropic key:
# ANTHROPIC_API_KEY=your-anthropic-key-here
```

4. Run the backend server:
```bash
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
yarn install
```

3. Set up environment variables in `frontend/.env`:
```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

4. Start the development server:
```bash
yarn start
```

The application will be available at `http://localhost:3000`

## 📁 Project Structure

```
mindvault/
├── backend/
│   ├── server.py              # FastAPI application
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Environment variables
├── frontend/
│   ├── src/
│   │   ├── App.js            # Main React component
│   │   ├── App.css           # Styles
│   │   └── components/ui/    # shadcn/ui components
│   ├── package.json          # Node.js dependencies
│   └── .env                  # Environment variables
└── README.md
```

## 🔧 API Endpoints

- `GET /api/` - Health check
- `POST /api/upload` - Upload documents (text/PDF)
- `POST /api/memories` - Create text memories/notes  
- `GET /api/memories` - Retrieve all memories
- `POST /api/search` - AI-powered semantic search
- `POST /api/chat` - Chat with AI about memories
- `DELETE /api/memories/{id}` - Delete a memory

## 🎨 UI Components

Built with shadcn/ui components including:
- Buttons, Cards, Dialogs
- Input fields, Text areas
- Badges, Separators
- Toast notifications
- Scroll areas

## 🔒 Environment Variables

### Backend (.env)
- `MONGO_URL`: MongoDB connection string
- `DB_NAME`: Database name
- `CORS_ORIGINS`: Allowed origins for CORS
- `EMERGENT_LLM_KEY`: Universal LLM key (recommended)
- `ANTHROPIC_API_KEY`: Alternative Anthropic key

### Frontend (.env)
- `REACT_APP_BACKEND_URL`: Backend API URL

## 🚢 Deployment

### Docker

1. Build backend:
```bash
cd backend
docker build -t mindvault-backend .
```

2. Build frontend:
```bash
cd frontend  
docker build -t mindvault-frontend .
```

### Environment-Specific Configuration

For production, update the `REACT_APP_BACKEND_URL` to point to your deployed backend URL.

## 🧪 Testing

Backend API testing script is included (`backend_test.py`):

```bash
cd backend
python backend_test.py
```

## 📝 Usage Examples

### Upload a Document
```javascript
const formData = new FormData();
formData.append('file', file);
formData.append('title', 'My Document');

fetch('/api/upload', {
  method: 'POST',
  body: formData
});
```

### Search Memories
```javascript
fetch('/api/search', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    query: "artificial intelligence documents",
    limit: 10
  })
});
```

### Chat with AI
```javascript
fetch('/api/chat', {
  method: 'POST', 
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    message: "What do you know about machine learning from my documents?"
  })
});
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

MIT License - feel free to use this project for personal or commercial purposes.

## 🆘 Support

For issues or questions:
1. Check the existing issues on GitHub
2. Create a new issue with detailed description
3. Include error logs and environment details

## 🎯 Roadmap

- [ ] Multi-modal support (images, audio)
- [ ] Advanced tagging system
- [ ] Team collaboration features
- [ ] Mobile app
- [ ] Browser extension
- [ ] API key management UI
- [ ] Export/import functionality

---

Built with ❤️ using Claude AI and modern web technologies.
