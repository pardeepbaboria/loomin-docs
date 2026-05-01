import React, { useState, useEffect } from 'react';
import './FilesPanel.css';
import { ApiService } from '../services/api';

interface Document {
  id: string;
  filename: string;
  created_at: string;
}

const FilesPanel: React.FC = () => {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [isUploading, setIsUploading] = useState<boolean>(false);

  useEffect(() => {
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    try {
      const docs = await ApiService.getDocuments();
      setDocuments(docs);
    } catch (error) {
      console.error('Failed to load documents:', error);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    // Validate file type
    const validTypes = ['.pdf', '.txt', '.md'];
    const fileExt = file.name.substring(file.name.lastIndexOf('.')).toLowerCase();
    
    if (!validTypes.includes(fileExt)) {
      alert('Only PDF, TXT, and MD files are supported.');
      return;
    }

    setIsUploading(true);
    try {
      await ApiService.uploadDocument(file);
      await loadDocuments();
      alert('Document uploaded successfully!');
    } catch (error) {
      alert('Failed to upload document.');
    } finally {
      setIsUploading(false);
      event.target.value = '';
    }
  };

  const handleDelete = async (docId: string) => {
    if (!window.confirm('Are you sure you want to delete this document?')) {
      return;
    }

    try {
      await ApiService.deleteDocument(docId);
      await loadDocuments();
    } catch (error) {
      alert('Failed to delete document.');
    }
  };

  return (
    <div className="files-panel">
      <div className="files-header">
        <h3>Document Library</h3>
        <label className="upload-button">
          {isUploading ? 'Uploading...' : 'Upload File'}
          <input
            type="file"
            accept=".pdf,.txt,.md"
            onChange={handleFileUpload}
            disabled={isUploading}
            style={{ display: 'none' }}
          />
        </label>
      </div>

      <div className="files-list">
        {documents.length === 0 ? (
          <div className="empty-state">
            <p>No documents uploaded yet.</p>
            <p className="empty-hint">Upload PDF, TXT, or MD files to enable RAG.</p>
          </div>
        ) : (
          documents.map(doc => (
            <div key={doc.id} className="file-item">
              <div className="file-info">
                <div className="file-name">{doc.filename}</div>
                <div className="file-date">
                  {new Date(doc.created_at).toLocaleDateString()}
                </div>
              </div>
              <button 
                className="delete-button"
                onClick={() => handleDelete(doc.id)}
                title="Delete document"
              >
                ×
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default FilesPanel;
