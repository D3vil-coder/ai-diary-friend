// InsightPanel.jsx
// This component displays the emotional insights generated from the user's journal entries.

import React, { useEffect, useState } from 'react';
import { TrendingUp, Heart, Lightbulb, Star, Calendar, Brain, Zap } from 'lucide-react';
import { getInsightsHistory, getEmotionalPatterns, generateCustomRangeInsights } from '../services/api';

const InsightPanel = ({ insights, userId, isLoading, onInsightsUpdate, setIsLoading }) => {
  // --- State Management ---
  const [historicalInsights, setHistoricalInsights] = useState([]);
  const [emotionalPatterns, setEmotionalPatterns] = useState([]);
  const [activeTab, setActiveTab] = useState('current');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');

  // --- Effects ---
  // Load historical data when the component mounts or the user ID changes.
  useEffect(() => {
    const loadHistoricalData = async () => {
      try {
        const [insightsRes, patternsRes] = await Promise.all([
          getInsightsHistory(userId),
          getEmotionalPatterns(userId)
        ]);
        
        setHistoricalInsights(insightsRes.insights || []);
        setEmotionalPatterns(patternsRes.patterns || []);
      } catch (error) {
        console.error('Error loading historical data:', error);
      }
    };
    loadHistoricalData();
  }, [userId]);

  // --- Event Handlers ---
  const handleGenerateCustomInsights = async (e) => {
    e.preventDefault();
    if (!startDate || !endDate) {
      alert('Please select both a start and end date.');
      return;
    }
    setIsLoading(true);
    try {
      const response = await generateCustomRangeInsights(userId, startDate, endDate);
      onInsightsUpdate(response.insights);
      setActiveTab('current');
    } catch (error) {
      console.error('Error generating custom insights:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // --- Render ---
  if (isLoading) {
    return (
      <div className="insight-panel">
        {/* ... loading state ... */}
      </div>
    );
  }

  return (
    <div className="insight-panel">
      <div className="panel-header">
        {/* ... header ... */}
      </div>

      <div className="insight-tabs">
        {/* ... tabs ... */}
      </div>

      <div className="insight-content">
        {activeTab === 'current' && (
          <div className="current-insights">
            {/* ... current insights ... */}
          </div>
        )}

        {activeTab === 'history' && (
          <div className="historical-insights">
            {/* ... historical insights ... */}
          </div>
        )}

        {activeTab === 'patterns' && (
          <div className="emotional-patterns">
            {/* ... emotional patterns ... */}
          </div>
        )}

        {activeTab === 'custom' && (
          <div className="custom-insights-form">
            {/* ... custom insights form ... */}
          </div>
        )}
      </div>
    </div>
  );
};

export default InsightPanel;