// ChatInterface.jsx
// This component provides the user interface for the chat functionality.

import React, { useState, useEffect, useRef } from 'react';
import MessageBubble from './MessageBubble';
import { sendChatMessage, getChatHistory } from '../services/api';
import { Send, Loader2, Heart } from 'lucide-react';

const ChatInterface = ({ userId, sessionId }) => {
  // --- State Management ---
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef(null);

  // --- Effects ---
  // Load chat history when the component mounts or the session ID changes.
  useEffect(() => {
    const loadChatHistory = async () => {
      if (!sessionId) return;
      try {
        const history = await getChatHistory(sessionId);
        if (history && history.history) {
          const formattedMessages = history.history.map(msg => ({
            type: msg.message_type,
            content: msg.content,
            timestamp: msg.timestamp,
            emotionalContext: msg.emotional_context
          }));
          setMessages(formattedMessages);
        }
      } catch (error) {
        console.error('Error loading chat history:', error);
      }
    };

    loadChatHistory();
  }, [sessionId]);

  // Automatically scroll to the bottom when new messages are added.
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // --- Event Handlers ---
  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    const userMessage = {
      type: 'user',
      content: inputValue.trim(),
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);
    setIsTyping(true);

    try {
      const response = await sendChatMessage({
        message: userMessage.content,
        user_id: userId,
        session_id: sessionId
      });

      const aiMessage = {
        type: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
        emotionalContext: response.emotion_analysis,
        referencedMemories: response.referenced_memories
      };

      setMessages(prev => [...prev, aiMessage]);
      
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        type: 'assistant',
        content: "Sorry bestie, I'm having some technical issues right now 😅 Can you try again?",
        timestamp: new Date().toISOString(),
        isError: true
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
      setIsTyping(false);
    }
  };

  // --- Render ---
  return (
    <div className="chat-interface">
      <div className="chat-header">
        {/* ... header content ... */}
      </div>

      <div className="messages-container">
        {messages.length === 0 ? (
          <div className="welcome-message">
            {/* ... welcome message ... */}
          </div>
        ) : (
          messages.map((message, index) => (
            <MessageBubble 
              key={index}
              message={message}
              showAvatar={index === 0 || messages[index-1]?.type !== message.type}
            />
          ))
        )}
        
        {isTyping && (
          <div className="typing-indicator">
            {/* ... typing indicator ... */}
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-container">
        <form onSubmit={handleSendMessage} className="chat-input-form">
          {/* ... input form ... */}
        </form>
      </div>
    </div>
  );
};

export default ChatInterface;