// MessageBubble.jsx
// This component renders a single message in the chat interface.

import React from 'react';
import { Heart, User } from 'lucide-react';

const MessageBubble = ({ message, showAvatar }) => {
  const { type, content, timestamp, emotionalContext, referencedMemories, isError } = message;

  // --- Helper Functions ---
  const formatTime = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString('en-US', { 
      hour: 'numeric', 
      minute: '2-digit',
      hour12: true 
    });
  };

  const getEmotionColor = (emotion) => {
    const emotionColors = {
      joy: '#FFD700',
      love: '#FF69B4',
      excitement: '#FF6B35',
      gratitude: '#32CD32',
      anxiety: '#FF6B6B',
      sadness: '#4682B4',
      anger: '#DC143C',
      fear: '#9932CC',
      neutral: '#808080',
      contemplation: '#20B2AA'
    };
    return emotionColors[emotion] || '#808080';
  };

  // --- Render ---
  return (
    <div className={`message-bubble ${type} ${isError ? 'error' : ''}`}>
      {showAvatar && (
        <div className="message-avatar">
          {type === 'user' ? <User size={24} /> : <Heart size={24} />}
        </div>
      )}
      
      <div className="message-content">
        <div className="message-text">{content}</div>
        
        {emotionalContext && type === 'user' && (
          <div className="emotion-indicator">
            <span 
              className="emotion-dot"
              style={{ backgroundColor: getEmotionColor(emotionalContext.primary_emotion) }}
            ></span>
            <span className="emotion-text">
              {emotionalContext.primary_emotion} ({emotionalContext.intensity}/10)
            </span>
          </div>
        )}
        
        {referencedMemories && referencedMemories.length > 0 && (
          <div className="referenced-memories">
            {/* ... referenced memories ... */}
          </div>
        )}
        
        <div className="message-time">{formatTime(timestamp)}</div>
      </div>
    </div>
  );
};

export default MessageBubble;