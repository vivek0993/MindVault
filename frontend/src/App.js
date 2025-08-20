import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";
import { Search, Upload, MessageCircle, Clock, FileText, Trash2, Plus, Bot, User, Send } from "lucide-react";
import { Button } from "./components/ui/button";
import { Input } from "./components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Badge } from "./components/ui/badge";
import { Separator } from "./components/ui/separator";
import { ScrollArea } from "./components/ui/scroll-area";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "./components/ui/dialog";
import { Textarea } from "./components/ui/textarea";
import { useToast } from "./hooks/use-toast";
import { Toaster } from "./components/ui/toaster";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [searchQuery, setSearchQuery] = useState("");
  const [memories, setMemories] = useState([]);
  const [searchResults, setSearchResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadTitle, setUploadTitle] = useState("");
  const [showChat, setShowChat] = useState(false);
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState("");
  const [isChatting, setIsChatting] = useState(false);
  const [newNoteTitle, setNewNoteTitle] = useState("");
  const [newNoteContent, setNewNoteContent] = useState("");
  const [showNewNote, setShowNewNote] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    loadMemories();
  }, []);

  const loadMemories = async () => {
    try {
      const response = await axios.get(`${API}/memories`);
      setMemories(response.data);
      if (!searchQuery) {
        setSearchResults(response.data);
      }
    } catch (error) {
      console.error("Failed to load memories:", error);
      toast({
        title: "Error",
        description: "Failed to load memories",
        variant: "destructive",
      });
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      setSearchResults(memories);
      return;
    }

    setIsSearching(true);
    try {
      const response = await axios.post(`${API}/search`, {
        query: searchQuery,
        limit: 20
      });
      setSearchResults(response.data);
    } catch (error) {
      console.error("Search failed:", error);
      toast({
        title: "Search Error",
        description: "Failed to search memories",
        variant: "destructive",
      });
    } finally {
      setIsSearching(false);
    }
  };

  const handleFileUpload = async () => {
    if (!selectedFile) return;

    setIsUploading(true);
    const formData = new FormData();
    formData.append('file', selectedFile);
    if (uploadTitle) {
      formData.append('title', uploadTitle);
    }

    try {
      await axios.post(`${API}/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      
      toast({
        title: "Success",
        description: "Document uploaded successfully!",
      });
      
      setSelectedFile(null);
      setUploadTitle("");
      loadMemories();
    } catch (error) {
      console.error("Upload failed:", error);
      toast({
        title: "Upload Error",
        description: "Failed to upload document",
        variant: "destructive",
      });
    } finally {
      setIsUploading(false);
    }
  };

  const handleCreateNote = async () => {
    if (!newNoteTitle.trim() || !newNoteContent.trim()) return;

    try {
      await axios.post(`${API}/memories`, {
        title: newNoteTitle,
        content: newNoteContent,
        content_type: "text"
      });
      
      toast({
        title: "Success",
        description: "Note created successfully!",
      });
      
      setNewNoteTitle("");
      setNewNoteContent("");
      setShowNewNote(false);
      loadMemories();
    } catch (error) {
      console.error("Failed to create note:", error);
      toast({
        title: "Error",
        description: "Failed to create note",
        variant: "destructive",
      });
    }
  };

  const handleChat = async () => {
    if (!chatInput.trim()) return;

    const userMessage = { type: 'user', content: chatInput, timestamp: new Date() };
    setChatMessages(prev => [...prev, userMessage]);
    setIsChatting(true);

    try {
      const response = await axios.post(`${API}/chat`, {
        message: chatInput
      });
      
      const aiMessage = {
        type: 'ai',
        content: response.data.response,
        sources: response.data.sources,
        timestamp: new Date()
      };
      
      setChatMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error("Chat failed:", error);
      const errorMessage = {
        type: 'ai',
        content: 'Sorry, I encountered an error while processing your request.',
        timestamp: new Date()
      };
      setChatMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsChatting(false);
      setChatInput("");
    }
  };

  const handleDeleteMemory = async (memoryId) => {
    try {
      await axios.delete(`${API}/memories/${memoryId}`);
      toast({
        title: "Success",
        description: "Memory deleted successfully!",
      });
      loadMemories();
    } catch (error) {
      console.error("Failed to delete memory:", error);
      toast({
        title: "Error",
        description: "Failed to delete memory",
        variant: "destructive",
      });
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent mb-4">
            MindVault
          </h1>
          <p className="text-xl text-slate-600 max-w-2xl mx-auto">
            Your AI-powered personal memory system. Upload, search, and chat with your documents and notes.
          </p>
        </div>

        {/* Search Bar */}
        <div className="mb-8">
          <div className="flex gap-4 max-w-4xl mx-auto">
            <div className="flex-1 relative">
              <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-slate-400 h-5 w-5" />
              <Input
                type="text"
                placeholder="Search your memories with natural language..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                className="pl-12 h-14 text-lg rounded-2xl border-2 border-slate-200 focus:border-indigo-500 shadow-lg"
              />
            </div>
            <Button 
              onClick={handleSearch} 
              disabled={isSearching}
              className="h-14 px-8 rounded-2xl bg-indigo-600 hover:bg-indigo-700 text-white font-medium shadow-lg"
            >
              {isSearching ? "Searching..." : "Search"}
            </Button>
          </div>
        </div>

        {/* Actions */}
        <div className="flex justify-center gap-4 mb-12">
          <Dialog>
            <DialogTrigger asChild>
              <Button className="flex items-center gap-2 h-12 px-6 rounded-xl bg-emerald-600 hover:bg-emerald-700 shadow-md">
                <Upload className="h-5 w-5" />
                Upload Document
              </Button>
            </DialogTrigger>
            <DialogContent className="sm:max-w-md">
              <DialogHeader>
                <DialogTitle>Upload Document</DialogTitle>
                <DialogDescription>
                  Upload a text file or PDF to add to your memory vault.
                </DialogDescription>
              </DialogHeader>
              <div className="space-y-4">
                <Input
                  type="file"
                  accept=".txt,.pdf"
                  onChange={(e) => setSelectedFile(e.target.files[0])}
                  className="cursor-pointer"
                />
                <Input
                  type="text"
                  placeholder="Document title (optional)"
                  value={uploadTitle}
                  onChange={(e) => setUploadTitle(e.target.value)}
                />
                <Button 
                  onClick={handleFileUpload} 
                  disabled={!selectedFile || isUploading}
                  className="w-full"
                >
                  {isUploading ? "Uploading..." : "Upload"}
                </Button>
              </div>
            </DialogContent>
          </Dialog>

          <Dialog open={showNewNote} onOpenChange={setShowNewNote}>
            <DialogTrigger asChild>
              <Button className="flex items-center gap-2 h-12 px-6 rounded-xl bg-blue-600 hover:bg-blue-700 shadow-md">
                <Plus className="h-5 w-5" />
                New Note
              </Button>
            </DialogTrigger>
            <DialogContent className="sm:max-w-2xl">
              <DialogHeader>
                <DialogTitle>Create New Note</DialogTitle>
                <DialogDescription>
                  Add a new text-based memory to your vault.
                </DialogDescription>
              </DialogHeader>
              <div className="space-y-4">
                <Input
                  type="text"
                  placeholder="Note title"
                  value={newNoteTitle}
                  onChange={(e) => setNewNoteTitle(e.target.value)}
                />
                <Textarea
                  placeholder="Write your note content here..."
                  value={newNoteContent}
                  onChange={(e) => setNewNoteContent(e.target.value)}
                  rows={8}
                />
                <Button 
                  onClick={handleCreateNote} 
                  disabled={!newNoteTitle.trim() || !newNoteContent.trim()}
                  className="w-full"
                >
                  Create Note
                </Button>
              </div>
            </DialogContent>
          </Dialog>

          <Button 
            onClick={() => setShowChat(!showChat)}
            className="flex items-center gap-2 h-12 px-6 rounded-xl bg-purple-600 hover:bg-purple-700 shadow-md"
          >
            <MessageCircle className="h-5 w-5" />
            AI Chat
          </Button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2">
            <div className="mb-6">
              <h2 className="text-2xl font-semibold text-slate-800 mb-4">
                {searchQuery ? `Search Results (${searchResults.length})` : `Your Memories (${memories.length})`}
              </h2>
              
              {searchResults.length === 0 ? (
                <Card className="p-12 text-center">
                  <div className="text-slate-500">
                    <FileText className="h-16 w-16 mx-auto mb-4 opacity-50" />
                    <p className="text-xl font-medium mb-2">No memories found</p>
                    <p>Upload documents or create notes to get started!</p>
                  </div>
                </Card>
              ) : (
                <div className="space-y-6">
                  {searchResults.map((memory) => (
                    <Card key={memory.id} className="shadow-md hover:shadow-lg transition-shadow">
                      <CardHeader className="pb-3">
                        <div className="flex justify-between items-start">
                          <div className="flex-1">
                            <CardTitle className="text-lg font-semibold text-slate-800 mb-2">
                              {memory.title}
                            </CardTitle>
                            <div className="flex items-center gap-4 text-sm text-slate-500">
                              <div className="flex items-center gap-1">
                                <Clock className="h-4 w-4" />
                                {formatDate(memory.created_at)}
                              </div>
                              <Badge variant="secondary">
                                {memory.content_type}
                              </Badge>
                              {memory.file_name && (
                                <Badge variant="outline">
                                  {memory.file_name}
                                </Badge>
                              )}
                            </div>
                          </div>
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => handleDeleteMemory(memory.id)}
                            className="text-red-500 hover:text-red-700 hover:bg-red-50"
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </CardHeader>
                      <CardContent>
                        {memory.summary && (
                          <div className="mb-3 p-3 bg-blue-50 rounded-lg">
                            <p className="text-sm font-medium text-blue-800 mb-1">AI Summary:</p>
                            <p className="text-blue-700">{memory.summary}</p>
                          </div>
                        )}
                        <p className="text-slate-700 line-clamp-4">
                          {memory.content.substring(0, 300)}
                          {memory.content.length > 300 && "..."}
                        </p>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Chat Sidebar */}
          {showChat && (
            <div className="lg:col-span-1">
              <Card className="h-[600px] flex flex-col shadow-lg">
                <CardHeader className="pb-3">
                  <CardTitle className="flex items-center gap-2">
                    <Bot className="h-5 w-5 text-purple-600" />
                    AI Assistant
                  </CardTitle>
                  <CardDescription>
                    Ask questions about your memories
                  </CardDescription>
                </CardHeader>
                <Separator />
                <CardContent className="flex-1 flex flex-col p-0">
                  <ScrollArea className="flex-1 p-4">
                    <div className="space-y-4">
                      {chatMessages.length === 0 && (
                        <div className="text-center text-slate-500 py-8">
                          <Bot className="h-12 w-12 mx-auto mb-4 opacity-50" />
                          <p>Start a conversation about your memories!</p>
                        </div>
                      )}
                      {chatMessages.map((message, index) => (
                        <div key={index} className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}>
                          <div className={`max-w-[85%] rounded-xl p-3 ${
                            message.type === 'user' 
                              ? 'bg-indigo-600 text-white' 
                              : 'bg-slate-100 text-slate-800'
                          }`}>
                            <div className="flex items-start gap-2">
                              {message.type === 'user' ? (
                                <User className="h-4 w-4 mt-1 flex-shrink-0" />
                              ) : (
                                <Bot className="h-4 w-4 mt-1 flex-shrink-0" />
                              )}
                              <div className="flex-1">
                                <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                                {message.sources && message.sources.length > 0 && (
                                  <div className="mt-2 pt-2 border-t border-slate-300">
                                    <p className="text-xs font-medium mb-1">Sources:</p>
                                    {message.sources.map((source, idx) => (
                                      <p key={idx} className="text-xs opacity-80">
                                        • {source.title}
                                      </p>
                                    ))}
                                  </div>
                                )}
                              </div>
                            </div>
                          </div>
                        </div>
                      ))}
                      {isChatting && (
                        <div className="flex justify-start">
                          <div className="bg-slate-100 rounded-xl p-3">
                            <div className="flex items-center gap-2">
                              <Bot className="h-4 w-4" />
                              <div className="flex space-x-1">
                                <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce"></div>
                                <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                                <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                              </div>
                            </div>
                          </div>
                        </div>
                      )}
                    </div>
                  </ScrollArea>
                  <Separator />
                  <div className="p-4">
                    <div className="flex gap-2">
                      <Input
                        type="text"
                        placeholder="Ask about your memories..."
                        value={chatInput}
                        onChange={(e) => setChatInput(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && !isChatting && handleChat()}
                        disabled={isChatting}
                        className="flex-1"
                      />
                      <Button 
                        onClick={handleChat} 
                        disabled={!chatInput.trim() || isChatting}
                        size="sm"
                        className="px-3"
                      >
                        <Send className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </div>
      </div>
      <Toaster />
    </div>
  );
}

export default App;