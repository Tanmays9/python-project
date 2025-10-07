import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { BarChart3, TrendingUp, Clock, Database, Download } from 'lucide-react';
import Plot from 'react-plotly.js';
import toast from 'react-hot-toast';
import { apiService } from '../utils/api';

const Analytics: React.FC = () => {
  const [analytics, setAnalytics] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [timeRange, setTimeRange] = useState('7d');

  useEffect(() => {
    fetchAnalytics();
  }, [timeRange]);

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      const data = await apiService.getAnalytics();
      setAnalytics(data);
    } catch (error) {
      console.error('Error fetching analytics:', error);
      toast.error('Failed to fetch analytics data');
    } finally {
      setLoading(false);
    }
  };

  const exportAnalytics = async () => {
    try {
      const data = await apiService.exportData('analytics');
      const blob = new Blob([JSON.stringify(data, null, 2)], {
        type: 'application/json',
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `analytics-${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      toast.success('Analytics data exported successfully');
    } catch (error) {
      console.error('Error exporting analytics:', error);
      toast.error('Failed to export analytics data');
    }
  };

  if (loading) {
    return (
      <div className="analytics">
        <div className="loading">
          <div className="spinner"></div>
          Loading analytics...
        </div>
      </div>
    );
  }

  const queryTrendsData = {
    x: analytics?.query_trends?.map((trend: any) => trend.date) || [],
    y: analytics?.query_trends?.map((trend: any) => trend.count) || [],
    type: 'scatter',
    mode: 'lines+markers',
    name: 'Queries',
    line: { color: '#667eea', width: 3 },
    marker: { size: 8 },
    fill: 'tonexty',
  };

  const sourceUsageData = {
    x: analytics?.most_used_sources?.map((source: any) => 
      source.sources?.join(', ') || 'Unknown'
    ) || [],
    y: analytics?.most_used_sources?.map((source: any) => source.count) || [],
    type: 'bar',
    marker: { color: '#667eea' },
  };

  const successRateData = {
    x: ['Successful', 'Failed'],
    y: [
      analytics?.successful_queries || 0,
      analytics?.failed_queries || 0
    ],
    type: 'pie',
    marker: {
      colors: ['#10b981', '#ef4444']
    },
  };

  return (
    <div className="analytics">
      <div className="container">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="analytics-header">
            <div>
              <h1>Analytics</h1>
              <p>Detailed insights into your AI assistant usage</p>
            </div>
            <div className="analytics-controls">
              <select
                value={timeRange}
                onChange={(e) => setTimeRange(e.target.value)}
                className="input"
              >
                <option value="1d">Last 24 hours</option>
                <option value="7d">Last 7 days</option>
                <option value="30d">Last 30 days</option>
                <option value="90d">Last 90 days</option>
              </select>
              <button
                className="btn btn-secondary"
                onClick={exportAnalytics}
              >
                <Download size={16} />
                Export
              </button>
            </div>
          </div>

          <div className="metrics-grid">
            <motion.div
              className="metric-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
            >
              <div className="metric-icon">
                <BarChart3 size={24} />
              </div>
              <div className="metric-content">
                <h3>{analytics?.total_queries || 0}</h3>
                <p>Total Queries</p>
                <span className="metric-change positive">+12%</span>
              </div>
            </motion.div>

            <motion.div
              className="metric-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <div className="metric-icon">
                <TrendingUp size={24} />
              </div>
              <div className="metric-content">
                <h3>
                  {Math.round(
                    ((analytics?.successful_queries || 0) / 
                     Math.max(analytics?.total_queries || 1, 1)) * 100
                  )}%
                </h3>
                <p>Success Rate</p>
                <span className="metric-change positive">+5%</span>
              </div>
            </motion.div>

            <motion.div
              className="metric-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
            >
              <div className="metric-icon">
                <Clock size={24} />
              </div>
              <div className="metric-content">
                <h3>{(analytics?.average_processing_time || 0).toFixed(2)}s</h3>
                <p>Avg Response Time</p>
                <span className="metric-change negative">-8%</span>
              </div>
            </motion.div>

            <motion.div
              className="metric-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 }}
            >
              <div className="metric-icon">
                <Database size={24} />
              </div>
              <div className="metric-content">
                <h3>{analytics?.most_used_sources?.length || 0}</h3>
                <p>Active Sources</p>
                <span className="metric-change positive">+2</span>
              </div>
            </motion.div>
          </div>

          <div className="charts-section">
            <motion.div
              className="chart-container"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.5 }}
            >
              <div className="chart-header">
                <h3>Query Trends</h3>
                <p>Daily query volume over time</p>
              </div>
              <Plot
                data={[queryTrendsData]}
                layout={{
                  width: '100%',
                  height: 400,
                  margin: { t: 40, r: 40, b: 40, l: 40 },
                  xaxis: { title: 'Date' },
                  yaxis: { title: 'Number of Queries' },
                  paper_bgcolor: 'rgba(0,0,0,0)',
                  plot_bgcolor: 'rgba(0,0,0,0)',
                }}
                config={{ displayModeBar: false }}
              />
            </motion.div>

            <motion.div
              className="chart-container"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.6 }}
            >
              <div className="chart-header">
                <h3>Source Usage</h3>
                <p>Most frequently used data sources</p>
              </div>
              <Plot
                data={[sourceUsageData]}
                layout={{
                  width: '100%',
                  height: 400,
                  margin: { t: 40, r: 40, b: 40, l: 40 },
                  xaxis: { title: 'Data Sources' },
                  yaxis: { title: 'Usage Count' },
                  paper_bgcolor: 'rgba(0,0,0,0)',
                  plot_bgcolor: 'rgba(0,0,0,0)',
                }}
                config={{ displayModeBar: false }}
              />
            </motion.div>
          </div>

          <div className="charts-section">
            <motion.div
              className="chart-container"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.7 }}
            >
              <div className="chart-header">
                <h3>Success Rate</h3>
                <p>Distribution of successful vs failed queries</p>
              </div>
              <Plot
                data={[successRateData]}
                layout={{
                  width: '100%',
                  height: 400,
                  margin: { t: 40, r: 40, b: 40, l: 40 },
                  paper_bgcolor: 'rgba(0,0,0,0)',
                  plot_bgcolor: 'rgba(0,0,0,0)',
                }}
                config={{ displayModeBar: false }}
              />
            </motion.div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default Analytics;
