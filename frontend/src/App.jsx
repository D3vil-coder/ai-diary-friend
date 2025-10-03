// App.jsx
// This is the main component of the application, responsible for the overall layout and state management.

import React, { useState, useEffect, useCallback } from 'react';
import { v4 as uuidv4 } from 'uuid';
import ChatInterface from './components/ChatInterface';
import Sidebar from './components/Sidebar';
import InsightPanel from './components/InsightPanel';
import LogPanel from './components/LogPanel';
import { getChatSessions, createChatSession, createOrGetUser } from './services/api';
import './styles/main.css';

function App() {
  // --- State Management ---
  const [currentView, setCurrentView] = useState('chat');
  const [userId, setUserId] = useState(null);
  const [chatSessions, setChatSessions] = useState([]);
  const [activeSessionId, setActiveSessionId] = useState(null);
  const [insights, setInsights] = useState([]);
  const [isLoading, setIsLoading] = useState(false);

  // --- User Initialization ---
  useEffect(() => {
    const initializeUser = async () => {
      // For demonstration purposes, a fixed user ID is used.
      const currentUserId = "9a27c136-cad1-45d6-923c-4de301afc7ca";
      localStorage.setItem('diary_user_id', currentUserId);

      try {
        // Ensure the user exists in the backend.
        await createOrGetUser({ 
          user_id: currentUserId,
          username: `user_${currentUserId.slice(0, 8)}`
        });
        setUserId(currentUserId);
      } catch (error) {
        console.error("Error initializing user in backend:", error);
      }
    };

    initializeUser();
  }, []);

  // --- Chat Session Management ---
  const handleCreateNewSession = useCallback(async () => {
    if (!userId) return;
    try {
      const newSession = await createChatSession({ user_id: userId });
      setChatSessions(prevSessions => [newSession, ...prevSessions]);
      setActiveSessionId(newSession.id);
      setCurrentView('chat');
    } catch (error) {
      console.error("Error creating new session:", error);
    }
  }, [userId]);

  useEffect(() => {
    if (!userId) return;

    const loadSessions = async () => {
      try {
        const sessions = await getChatSessions(userId);
        if (sessions && sessions.length > 0) {
          setChatSessions(sessions);
          setActiveSessionId(sessions[0].id);
        } else {
          handleCreateNewSession();
        }
      } catch (error) {
        console.error("Error loading chat sessions:", error);
      }
    };

    loadSessions();
  }, [userId, handleCreateNewSession]);

  const handleSessionSelect = (sessionId) => {
    setActiveSessionId(sessionId);
    setCurrentView('chat');
  };

  // --- Render ---
  return (
    <div className="app">
      <Sidebar 
        currentView={currentView}
        onViewChange={setCurrentView}
        userId={userId}
        onInsightsUpdate={setInsights}
        setIsLoading={setIsLoading}
        chatSessions={chatSessions}
        activeSessionId={activeSessionId}
        onNewChat={handleCreateNewSession}
        onSessionSelect={handleSessionSelect}
      />
      
      <main className="main-content">
        {currentView === 'chat' && activeSessionId && (
          <ChatInterface 
            key={activeSessionId} // Re-mount the component when the session changes.
            userId={userId}
            sessionId={activeSessionId}
          />
        )}
        
        {currentView === 'insights' && (
          <InsightPanel 
            insights={insights}
            userId={userId}
            isLoading={isLoading}
            onInsightsUpdate={setInsights}
            setIsLoading={setIsLoading}
          />
        )}

        {currentView === 'logs' && (
          <LogPanel />
        )}
      </main>
    </div>
  );
}

export default App;