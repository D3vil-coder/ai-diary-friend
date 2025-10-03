// Sidebar.jsx
// This component renders the sidebar, which includes navigation, chat history, and insight generation.

import React, { useState } from 'react';
import { MessageCircle, TrendingUp, Calendar, Sparkles, Coffee, Plus, MessageSquare, Zap, FileText } from 'lucide-react';
import { generateWeeklyInsights, generateMonthlyInsights, generateAllTimeInsights } from '../services/api';

const Sidebar = ({ 
  currentView, 
  onViewChange, 
  userId, 
  onInsightsUpdate, 
  setIsLoading, 
  chatSessions, 
  activeSessionId, 
  onNewChat, 
  onSessionSelect 
}) => {
  // --- State Management ---
  const [generatingInsights, setGeneratingInsights] = useState(false);
  const [lastInsightType, setLastInsightType] = useState(null);
  const [insightsExpanded, setInsightsExpanded] = useState(true);

  // --- Event Handlers ---
  const handleGenerateInsights = async (period) => {
    setGeneratingInsights(true);
    setLastInsightType(period);
    setIsLoading(true);

    try {
      let response;
      if (period === 'weekly') {
        response = await generateWeeklyInsights(userId);
      } else if (period === 'monthly') {
        response = await generateMonthlyInsights(userId);
      } else if (period === 'all-time') {
        response = await generateAllTimeInsights(userId);
      }
      
      onInsightsUpdate(response.insights);
      onViewChange('insights');
      
    } catch (error) {
      console.error(`Error generating ${period} insights:`, error);
    } finally {
      setGeneratingInsights(false);
      setLastInsightType(null);
      setIsLoading(false);
    }
  };

  // --- Render ---
  return (
    <div className="sidebar">
      <div className="sidebar-header">
        {/* ... header ... */}
      </div>

      <nav className="sidebar-nav">
        {/* ... navigation ... */}
      </nav>

      <div className="sidebar-chats">
        {/* ... chat history ... */}
      </div>

      <div className="sidebar-actions">
        {/* ... insight generation ... */}
      </div>

      <div className="sidebar-footer">
        {/* ... footer ... */}
      </div>
    </div>
  );
};

export default Sidebar;