import React, { useState } from 'react';
import './Sidebar.css';
import ChatPanel from './ChatPanel';
import FilesPanel from './FilesPanel';

interface SidebarProps {
  selectedText: string;
  selectedModel: string;
  documentContent: string;
  onDocumentUpdate: (content: string) => void;
}

const Sidebar: React.FC<SidebarProps> = ({ 
  selectedText, 
  selectedModel, 
  documentContent,
  onDocumentUpdate 
}) => {
  const [activeTab, setActiveTab] = useState<'chat' | 'files'>('chat');

  return (
    <div className="sidebar">
      <div className="sidebar-tabs">
        <button 
          className={activeTab === 'chat' ? 'active' : ''}
          onClick={() => setActiveTab('chat')}
        >
          AI Assistant
        </button>
        <button 
          className={activeTab === 'files' ? 'active' : ''}
          onClick={() => setActiveTab('files')}
        >
          Files
        </button>
      </div>
      <div className="sidebar-content">
        {activeTab === 'chat' ? (
          <ChatPanel 
            selectedText={selectedText}
            selectedModel={selectedModel}
            documentContent={documentContent}
            onDocumentUpdate={onDocumentUpdate}
          />
        ) : (
          <FilesPanel />
        )}
      </div>
    </div>
  );
};

export default Sidebar;
