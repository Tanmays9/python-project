import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Send, Loader, Bot, User, Trash2, Download } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';
import toast from 'react-hot-toast';
import { apiService } from '../utils/api';

interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sources?: string[];
  processingTime?: number;
}

const QueryInterface: React.FC = () => {
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedSources, setSelectedSources] = useState<string[]>([]);

  const availableSources = [
    { id: 'sample_files', name: 'Sample Files', type: 'file' },
    { id: 'sample_db', name: 'Sample Database', type: 'database' },
  ];

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || loading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: query,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setLoading(true);

    try {
      const response = await apiService.processQuery({
        query,
        sources: selectedSources.length > 0 ? selectedSources : undefined,
      });

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: response.answer,
        timestamp: new Date(),
        sources: response.sources_used,
        processingTime: response.processing_time,
      };

      setMessages(prev => [...prev, assistantMessage]);
      setQuery('');
    } catch (error) {
      console.error('Error processing query:', error);
      toast.error('Failed to process query. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const clearHistory = async () => {
    try {
      await apiService.clearConversationHistory();
      setMessages([]);
      toast.success('Conversation history cleared');
    } catch (error) {
      console.error('Error clearing history:', error);
      toast.error('Failed to clear conversation history');
    }
  };

  const exportConversation = () => {
    const conversationData = {
      messages: messages.map(msg => ({
        type: msg.type,
        content: msg.content,
        timestamp: msg.timestamp.toISOString(),
        sources: msg.sources,
        processingTime: msg.processingTime,
      })),
      exportedAt: new Date().toISOString(),
    };

    const blob = new Blob([JSON.stringify(conversationData, null, 2)], {
      type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `conversation-${new Date().toISOString().split('T')[0]}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="query-interface">
      <div className="container">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="query-header">
            <h1>Query Interface</h1>
            <p>Ask questions and get AI-powered answers from your data sources</p>
          </div>

          <div className="query-controls">
            <div className="sources-selector">
              <label>Data Sources:</label>
              <div className="sources-list">
                {availableSources.map(source => (
                  <label key={source.id} className="source-checkbox">
                    <input
                      type="checkbox"
                      checked={selectedSources.includes(source.id)}
                      onChange={(e) => {
                        if (e.target.checked) {
                          setSelectedSources(prev => [...prev, source.id]);
                        } else {
                          setSelectedSources(prev => prev.filter(id => id !== source.id));
                        }
                      }}
                    />
                    <span>{source.name}</span>
                  </label>
                ))}
              </div>
            </div>

            <div className="query-actions">
              <button
                className="btn btn-secondary"
                onClick={clearHistory}
                disabled={messages.length === 0}
              >
                <Trash2 size={16} />
                Clear History
              </button>
              <button
                className="btn btn-secondary"
                onClick={exportConversation}
                disabled={messages.length === 0}
              >
                <Download size={16} />
                Export
              </button>
            </div>
          </div>

          <div className="chat-container">
            <div className="messages-list">
              {messages.length === 0 ? (
                <div className="empty-state">
                  <Bot size={48} />
                  <h3>Start a conversation</h3>
                  <p>Ask me anything about your data sources</p>
                </div>
              ) : (
                messages.map((message, index) => (
                  <motion.div
                    key={message.id}
                    className={`message ${message.type}`}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.1 }}
                  >
                    <div className="message-avatar">
                      {message.type === 'user' ? <User size={20} /> : <Bot size={20} />}
                    </div>
                    <div className="message-content">
                      <div className="message-header">
                        <span className="message-type">
                          {message.type === 'user' ? 'You' : 'AI Assistant'}
                        </span>
                        <span className="message-time">
                          {message.timestamp.toLocaleTimeString()}
                        </span>
                        {message.processingTime && (
                          <span className="processing-time">
                            {message.processingTime.toFixed(2)}s
                          </span>
                        )}
                      </div>
                      <div className="message-text">
                        {message.type === 'assistant' ? (
                          <ReactMarkdown
                            components={{
                              code({ node, inline, className, children, ...props }) {
                                const match = /language-(\w+)/.exec(className || '');
                                return !inline && match ? (
                                  <SyntaxHighlighter
                                    style={tomorrow}
                                    language={match[1]}
                                    PreTag="div"
                                    {...props}
                                  >
                                    {String(children).replace(/\n$/, '')}
                                  </SyntaxHighlighter>
                                ) : (
                                  <code className={className} {...props}>
                                    {children}
                                  </code>
                                );
                              },
                            }}
                          >
                            {message.content}
                          </ReactMarkdown>
                        ) : (
                          <p>{message.content}</p>
                        )}
                      </div>
                      {message.sources && message.sources.length > 0 && (
                        <div className="message-sources">
                          <strong>Sources:</strong> {message.sources.join(', ')}
                        </div>
                      )}
                    </div>
                  </motion.div>
                ))
              )}
              {loading && (
                <motion.div
                  className="message assistant loading"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                >
                  <div className="message-avatar">
                    <Bot size={20} />
                  </div>
                  <div className="message-content">
                    <div className="loading-indicator">
                      <Loader size={16} className="spinner" />
                      <span>Processing your query...</span>
                    </div>
                  </div>
                </motion.div>
              )}
            </div>

            <form onSubmit={handleSubmit} className="query-form">
              <div className="input-group">
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Ask me anything..."
                  className="input"
                  disabled={loading}
                />
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={!query.trim() || loading}
                >
                  <Send size={16} />
                </button>
              </div>
            </form>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default QueryInterface;
