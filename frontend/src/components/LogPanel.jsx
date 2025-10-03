// LogPanel.jsx
// This component displays the application logs fetched from the backend.

import React, { useEffect, useState } from 'react';
import { getLogs } from '../services/api';
import { FileText } from 'lucide-react';

const LogPanel = () => {
  // --- State Management ---
  const [logs, setLogs] = useState([]);
  const [isLoading, setIsLoading] = useState(false);

  // --- Effects ---
  // Load logs when the component mounts.
  useEffect(() => {
    const loadLogs = async () => {
      setIsLoading(true);
      try {
        const response = await getLogs();
        setLogs(response || []);
      } catch (error) {
        console.error('Error loading logs:', error);
      } finally {
        setIsLoading(false);
      }
    };
    loadLogs();
  }, []);

  // --- Helper Functions ---
  const getLogLevelColor = (level) => {
    const colors = {
      INFO: 'text-blue-500',
      WARNING: 'text-yellow-500',
      ERROR: 'text-red-500',
      DEBUG: 'text-gray-500',
    };
    return colors[level] || 'text-gray-500';
  };

  // --- Render ---
  if (isLoading) {
    return (
      <div className="log-panel">
        <div className="loading-state">
          <h3>Loading logs...</h3>
        </div>
      </div>
    );
  }

  return (
    <div className="log-panel">
      <div className="panel-header">
        <h2>
          <FileText className="header-icon" />
          Application Logs
        </h2>
        <p>See what's happening under the hood.</p>
      </div>
      <div className="log-content">
        <div className="log-table-container">
          <table className="log-table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Level</th>
                <th>Message</th>
                <th>User ID</th>
                <th>Agent</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={log.id}>
                  <td>{new Date(log.timestamp).toLocaleString()}</td>
                  <td className={getLogLevelColor(log.level)}>{log.level}</td>
                  <td>{log.message}</td>
                  <td>{log.user_id}</td>
                  <td>{log.agent_name}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default LogPanel;