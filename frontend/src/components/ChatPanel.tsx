import React, { useState, useRef, useEffect } from 'react';
import './ChatPanel.css';
import { ApiService } from '../services/api';

interface ChatPanelProps {
  selectedText: string;
  selectedModel: string;
  documentContent: string;
  onDocumentUpdate: (content: string) => void;
}

interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  citations?: Array<{ source: string; text: string }>;
  metadata?: any;
}

const ChatPanel: React.FC<ChatPanelProps> = ({ 
  selectedText, 
  selectedModel, 
  documentContent,
  onDocumentUpdate 
}) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: input
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await ApiService.chat(input, selectedModel, documentContent);
      
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: response.response,
        citations: response.citations,
        metadata: response.metadata
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: 'Error: Failed to get response from AI assistant.'
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSummarize = async () => {
    if (!selectedText) {
      alert('Please select text in the editor first.');
      return;
    }

    setIsLoading(true);
    try {
      const response = await ApiService.editText(selectedText, 'summarize', selectedModel);
      
      const message: Message = {
        id: Date.now().toString(),
        type: 'assistant',
        content: `Summary:\n\n${response.result}`,
        metadata: response.metadata
      };
      
      setMessages(prev => [...prev, message]);
    } catch (error) {
      alert('Failed to summarize text.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleImprove = async () => {
    if (!selectedText) {
      alert('Please select text in the editor first.');
      return;
    }

    setIsLoading(true);
    try {
      const response = await ApiService.editText(selectedText, 'improve', selectedModel);
      
      const message: Message = {
        id: Date.now().toString(),
        type: 'assistant',
        content: `Improved version:\n\n${response.result}`,
        metadata: response.metadata
      };
      
      setMessages(prev => [...prev, message]);
    } catch (error) {
      alert('Failed to improve text.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="chat-panel">
      <div className="chat-actions">
        <button onClick={handleSummarize} disabled={!selectedText || isLoading}>
          Summarize
        </button>
        <button onClick={handleImprove} disabled={!selectedText || isLoading}>
          Improve
        </button>
      </div>
      
      <div className="chat-messages">
        {messages.map(message => (
          <div key={message.id} className={`message ${message.type}`}>
            <div className="message-content">{message.content}</div>
            {message.citations && message.citations.length > 0 && (
              <div className="message-citations">
                <strong>Sources:</strong>
                {message.citations.map((citation, idx) => (
                  <div key={idx} className="citation">
                    <span className="citation-source">{citation.source}</span>
                    <span className="citation-text">{citation.text}</span>
                  </div>
                ))}
              </div>
            )}
            {message.metadata && (
              <div className="message-metadata">
                {message.metadata.tokens_per_second && (
                  <span>{message.metadata.tokens_per_second.toFixed(1)} tokens/s</span>
                )}
                {message.metadata.total_time && (
                  <span>{message.metadata.total_time.toFixed(2)}s</span>
                )}
              </div>
            )}
          </div>
        ))}
        {isLoading && (
          <div className="message assistant loading">
            <div className="loading-dots">
              <span>.</span><span>.</span><span>.</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSend()}
          placeholder="Ask a question about your documents..."
          disabled={isLoading}
        />
        <button onClick={handleSend} disabled={isLoading || !input.trim()}>
          Send
        </button>
      </div>
    </div>
  );
};

export default ChatPanel;
