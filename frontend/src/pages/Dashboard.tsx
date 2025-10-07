import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  MessageSquare, 
  BarChart3, 
  Database, 
  Zap,
  TrendingUp,
  Users,
  Clock
} from 'lucide-react';
import Plot from 'react-plotly.js';
import { apiService } from '../utils/api';

const Dashboard: React.FC = () => {
  const [analytics, setAnalytics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const data = await apiService.getAnalytics();
      setAnalytics(data);
    } catch (error) {
      console.error('Error fetching analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const stats = [
    {
      title: 'Total Queries',
      value: analytics?.total_queries || 0,
      icon: MessageSquare,
      color: '#667eea',
      change: '+12%'
    },
    {
      title: 'Success Rate',
      value: `${Math.round(((analytics?.successful_queries || 0) / Math.max(analytics?.total_queries || 1, 1)) * 100)}%`,
      icon: TrendingUp,
      color: '#10b981',
      change: '+5%'
    },
    {
      title: 'Avg Response Time',
      value: `${(analytics?.average_processing_time || 0).toFixed(2)}s`,
      icon: Clock,
      color: '#f59e0b',
      change: '-8%'
    },
    {
      title: 'Data Sources',
      value: analytics?.most_used_sources?.length || 0,
      icon: Database,
      color: '#8b5cf6',
      change: '+2'
    }
  ];

  const queryTrendsData = {
    x: analytics?.query_trends?.map((trend: any) => trend.date) || [],
    y: analytics?.query_trends?.map((trend: any) => trend.count) || [],
    type: 'scatter',
    mode: 'lines+markers',
    name: 'Queries',
    line: { color: '#667eea', width: 3 },
    marker: { size: 8 }
  };

  const sourceUsageData = {
    x: analytics?.most_used_sources?.map((source: any) => source.sources?.join(', ') || 'Unknown') || [],
    y: analytics?.most_used_sources?.map((source: any) => source.count) || [],
    type: 'bar',
    marker: { color: '#667eea' }
  };

  if (loading) {
    return (
      <div className="dashboard">
        <div className="loading">
          <div className="spinner"></div>
          Loading dashboard...
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <div className="container">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="dashboard-header">
            <h1>Dashboard</h1>
            <p>Overview of your AI Knowledge Assistant</p>
          </div>

          <div className="stats-grid">
            {stats.map((stat, index) => {
              const Icon = stat.icon;
              return (
                <motion.div
                  key={stat.title}
                  className="stat-card"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.1 }}
                >
                  <div className="stat-icon" style={{ backgroundColor: stat.color }}>
                    <Icon size={24} />
                  </div>
                  <div className="stat-content">
                    <h3>{stat.value}</h3>
                    <p>{stat.title}</p>
                    <span className="stat-change" style={{ color: stat.color }}>
                      {stat.change}
                    </span>
                  </div>
                </motion.div>
              );
            })}
          </div>

          <div className="charts-grid">
            <motion.div
              className="chart-card"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2 }}
            >
              <h3>Query Trends</h3>
              <Plot
                data={[queryTrendsData]}
                layout={{
                  width: '100%',
                  height: 300,
                  margin: { t: 30, r: 30, b: 30, l: 30 },
                  xaxis: { title: 'Date' },
                  yaxis: { title: 'Number of Queries' },
                  paper_bgcolor: 'rgba(0,0,0,0)',
                  plot_bgcolor: 'rgba(0,0,0,0)',
                }}
                config={{ displayModeBar: false }}
              />
            </motion.div>

            <motion.div
              className="chart-card"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.3 }}
            >
              <h3>Source Usage</h3>
              <Plot
                data={[sourceUsageData]}
                layout={{
                  width: '100%',
                  height: 300,
                  margin: { t: 30, r: 30, b: 30, l: 30 },
                  xaxis: { title: 'Data Sources' },
                  yaxis: { title: 'Usage Count' },
                  paper_bgcolor: 'rgba(0,0,0,0)',
                  plot_bgcolor: 'rgba(0,0,0,0)',
                }}
                config={{ displayModeBar: false }}
              />
            </motion.div>
          </div>

          <motion.div
            className="recent-activity"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
          >
            <h3>Recent Activity</h3>
            <div className="activity-list">
              <div className="activity-item">
                <div className="activity-icon">
                  <Zap size={16} />
                </div>
                <div className="activity-content">
                  <p>System initialized successfully</p>
                  <span>2 minutes ago</span>
                </div>
              </div>
              <div className="activity-item">
                <div className="activity-icon">
                  <Database size={16} />
                </div>
                <div className="activity-content">
                  <p>Data sources connected</p>
                  <span>5 minutes ago</span>
                </div>
              </div>
              <div className="activity-item">
                <div className="activity-icon">
                  <MessageSquare size={16} />
                </div>
                <div className="activity-content">
                  <p>First query processed</p>
                  <span>10 minutes ago</span>
                </div>
              </div>
            </div>
          </motion.div>
        </motion.div>
      </div>
    </div>
  );
};

export default Dashboard;
