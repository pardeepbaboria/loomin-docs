import React, { useState, useEffect } from 'react';
import './App.css';
import Editor from './components/Editor';
import Sidebar from './components/Sidebar';
import { ApiService } from './services/api';

const App: React.FC = () => {
  const [selectedText, setSelectedText] = useState<string>('');
  const [documentContent, setDocumentContent] = useState<string>('# Welcome to Loomin-Docs\n\nStart typing your document here...');
  const [models, setModels] = useState<string[]>(['llama3', 'mistral']);
  const [selectedModel, setSelectedModel] = useState<string>('llama3');
  const [contextUsage, setContextUsage] = useState<number>(0);

  useEffect(() => {
    loadModels();
  }, []);

  useEffect(() => {
    updateContextUsage();
  }, [documentContent, selectedModel]);

  const loadModels = async () => {
    try {
      const modelList = await ApiService.getModels();
      if (modelList.length > 0) {
        setModels(modelList);
        setSelectedModel(modelList[0]);
      }
    } catch (error) {
      console.error('Failed to load models:', error);
    }
  };

  const updateContextUsage = async () => {
    try {
      const usage = await ApiService.getContextUsage(documentContent.length, selectedModel);
      setContextUsage(usage.usage_percentage);
    } catch (error) {
      console.error('Failed to update context usage:', error);
    }
  };

  const handleTextSelection = (text: string) => {
    setSelectedText(text);
  };

  const handleDocumentUpdate = (content: string) => {
    setDocumentContent(content);
  };

  const handleModelChange = (model: string) => {
    setSelectedModel(model);
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>Loomin-Docs</h1>
        <div className="header-info">
          <div className="model-selector">
            <label>Model:</label>
            <select value={selectedModel} onChange={(e) => handleModelChange(e.target.value)}>
              {models.map(model => (
                <option key={model} value={model}>{model}</option>
              ))}
            </select>
          </div>
          <div className="context-indicator">
            <label>Context Usage:</label>
            <div className="progress-bar">
              <div 
                className="progress-fill" 
                style={{ 
                  width: `${Math.min(contextUsage, 100)}%`,
                  backgroundColor: contextUsage > 80 ? '#ff4444' : contextUsage > 60 ? '#ffaa00' : '#44ff44'
                }}
              />
            </div>
            <span>{contextUsage.toFixed(1)}%</span>
          </div>
        </div>
      </header>
      <div className="app-content">
        <Editor 
          content={documentContent}
          onContentChange={handleDocumentUpdate}
          onTextSelection={handleTextSelection}
        />
        <Sidebar 
          selectedText={selectedText}
          selectedModel={selectedModel}
          documentContent={documentContent}
          onDocumentUpdate={handleDocumentUpdate}
        />
      </div>
    </div>
  );
};

export default App;
