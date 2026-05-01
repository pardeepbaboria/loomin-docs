import React, { useState, useRef, useEffect } from 'react';
import './Editor.css';

interface EditorProps {
  content: string;
  onContentChange: (content: string) => void;
  onTextSelection: (text: string) => void;
}

const Editor: React.FC<EditorProps> = ({ content, onContentChange, onTextSelection }) => {
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const [isMarkdownMode, setIsMarkdownMode] = useState<boolean>(true);

  useEffect(() => {
    const handleSelection = () => {
      const textarea = textareaRef.current;
      if (textarea) {
        const selectedText = textarea.value.substring(
          textarea.selectionStart,
          textarea.selectionEnd
        );
        if (selectedText) {
          onTextSelection(selectedText);
        }
      }
    };

    const textarea = textareaRef.current;
    if (textarea) {
      textarea.addEventListener('mouseup', handleSelection);
      textarea.addEventListener('keyup', handleSelection);
      
      return () => {
        textarea.removeEventListener('mouseup', handleSelection);
        textarea.removeEventListener('keyup', handleSelection);
      };
    }
  }, [onTextSelection]);

  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    onContentChange(e.target.value);
  };

  const insertMarkdown = (syntax: string, placeholder: string = '') => {
    const textarea = textareaRef.current;
    if (!textarea) return;

    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    const selectedText = textarea.value.substring(start, end);
    const textToInsert = selectedText || placeholder;
    
    let newText = '';
    let cursorOffset = 0;

    switch (syntax) {
      case 'bold':
        newText = `**${textToInsert}**`;
        cursorOffset = selectedText ? newText.length : 2;
        break;
      case 'italic':
        newText = `*${textToInsert}*`;
        cursorOffset = selectedText ? newText.length : 1;
        break;
      case 'heading':
        newText = `## ${textToInsert}`;
        cursorOffset = selectedText ? newText.length : 3;
        break;
      case 'list':
        newText = `- ${textToInsert}`;
        cursorOffset = selectedText ? newText.length : 2;
        break;
      case 'code':
        newText = `\`${textToInsert}\``;
        cursorOffset = selectedText ? newText.length : 1;
        break;
      default:
        return;
    }

    const newContent = 
      textarea.value.substring(0, start) + 
      newText + 
      textarea.value.substring(end);
    
    onContentChange(newContent);

    setTimeout(() => {
      textarea.focus();
      textarea.setSelectionRange(start + cursorOffset, start + cursorOffset);
    }, 0);
  };

  return (
    <div className="editor-container">
      <div className="editor-toolbar">
        <button onClick={() => insertMarkdown('bold', 'bold text')} title="Bold">
          <strong>B</strong>
        </button>
        <button onClick={() => insertMarkdown('italic', 'italic text')} title="Italic">
          <em>I</em>
        </button>
        <button onClick={() => insertMarkdown('heading', 'Heading')} title="Heading">
          H
        </button>
        <button onClick={() => insertMarkdown('list', 'List item')} title="List">
          ≡
        </button>
        <button onClick={() => insertMarkdown('code', 'code')} title="Code">
          &lt;/&gt;
        </button>
        <div className="toolbar-spacer"></div>
        <button 
          className={isMarkdownMode ? 'active' : ''}
          onClick={() => setIsMarkdownMode(!isMarkdownMode)}
          title="Toggle Markdown Mode"
        >
          {isMarkdownMode ? 'Markdown' : 'Plain Text'}
        </button>
      </div>
      <textarea
        ref={textareaRef}
        className="editor-textarea"
        value={content}
        onChange={handleChange}
        placeholder="Start typing your document..."
        spellCheck={true}
      />
    </div>
  );
};

export default Editor;
