import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Database, 
  Plus, 
  Settings, 
  Trash2, 
  CheckCircle, 
  XCircle,
  FileText,
  Server,
  Globe
} from 'lucide-react';
import toast from 'react-hot-toast';
import { apiService } from '../utils/api';

interface DataSource {
  name: string;
  type: string;
  description: string;
  status: 'connected' | 'disconnected' | 'error';
  config?: Record<string, any>;
}

const DataSources: React.FC = () => {
  const [sources, setSources] = useState<DataSource[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const [newSource, setNewSource] = useState({
    name: '',
    type: 'file',
    config: {} as Record<string, any>,
  });

  useEffect(() => {
    fetchSources();
  }, []);

  const fetchSources = async () => {
    try {
      setLoading(true);
      const response = await apiService.listDataSources();
      setSources(response.sources);
    } catch (error) {
      console.error('Error fetching sources:', error);
      toast.error('Failed to fetch data sources');
    } finally {
      setLoading(false);
    }
  };

  const handleAddSource = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newSource.name.trim()) {
      toast.error('Please enter a source name');
      return;
    }

    try {
      await apiService.registerDataSource({
        name: newSource.name,
        source_type: newSource.type,
        config: newSource.config,
      });

      toast.success('Data source registered successfully');
      setShowAddForm(false);
      setNewSource({ name: '', type: 'file', config: {} });
      fetchSources();
    } catch (error) {
      console.error('Error registering source:', error);
      toast.error('Failed to register data source');
    }
  };

  const getSourceIcon = (type: string) => {
    switch (type) {
      case 'file':
        return <FileText size={20} />;
      case 'database':
        return <Database size={20} />;
      case 'api':
        return <Globe size={20} />;
      default:
        return <Server size={20} />;
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'connected':
        return <CheckCircle size={16} className="text-green-500" />;
      case 'disconnected':
        return <XCircle size={16} className="text-gray-400" />;
      case 'error':
        return <XCircle size={16} className="text-red-500" />;
      default:
        return <XCircle size={16} className="text-gray-400" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'connected':
        return 'bg-green-100 text-green-800';
      case 'disconnected':
        return 'bg-gray-100 text-gray-800';
      case 'error':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  if (loading) {
    return (
      <div className="data-sources">
        <div className="loading">
          <div className="spinner"></div>
          Loading data sources...
        </div>
      </div>
    );
  }

  return (
    <div className="data-sources">
      <div className="container">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="sources-header">
            <div>
              <h1>Data Sources</h1>
              <p>Manage your data sources and integrations</p>
            </div>
            <button
              className="btn btn-primary"
              onClick={() => setShowAddForm(true)}
            >
              <Plus size={16} />
              Add Source
            </button>
          </div>

          <div className="sources-grid">
            {sources.map((source, index) => (
              <motion.div
                key={source.name}
                className="source-card"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <div className="source-header">
                  <div className="source-info">
                    <div className="source-icon">
                      {getSourceIcon(source.type)}
                    </div>
                    <div>
                      <h3>{source.name}</h3>
                      <p>{source.description}</p>
                    </div>
                  </div>
                  <div className="source-actions">
                    <span className={`status-badge ${getStatusColor(source.status)}`}>
                      {getStatusIcon(source.status)}
                      {source.status}
                    </span>
                    <button className="btn-icon">
                      <Settings size={16} />
                    </button>
                    <button className="btn-icon">
                      <Trash2 size={16} />
                    </button>
                  </div>
                </div>
                
                <div className="source-details">
                  <div className="detail-item">
                    <span className="detail-label">Type:</span>
                    <span className="detail-value">{source.type}</span>
                  </div>
                  {source.config && Object.keys(source.config).length > 0 && (
                    <div className="detail-item">
                      <span className="detail-label">Configuration:</span>
                      <span className="detail-value">
                        {Object.keys(source.config).length} settings
                      </span>
                    </div>
                  )}
                </div>
              </motion.div>
            ))}
          </div>

          {sources.length === 0 && (
            <motion.div
              className="empty-state"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.3 }}
            >
              <Database size={48} />
              <h3>No data sources configured</h3>
              <p>Add your first data source to start using the AI assistant</p>
              <button
                className="btn btn-primary"
                onClick={() => setShowAddForm(true)}
              >
                <Plus size={16} />
                Add Source
              </button>
            </motion.div>
          )}
        </motion.div>
      </div>

      {showAddForm && (
        <motion.div
          className="modal-overlay"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={() => setShowAddForm(false)}
        >
          <motion.div
            className="modal"
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0.9, opacity: 0 }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="modal-header">
              <h2>Add Data Source</h2>
              <button
                className="btn-icon"
                onClick={() => setShowAddForm(false)}
              >
                <XCircle size={20} />
              </button>
            </div>

            <form onSubmit={handleAddSource} className="modal-form">
              <div className="form-group">
                <label>Source Name</label>
                <input
                  type="text"
                  value={newSource.name}
                  onChange={(e) => setNewSource(prev => ({ ...prev, name: e.target.value }))}
                  placeholder="Enter source name"
                  className="input"
                  required
                />
              </div>

              <div className="form-group">
                <label>Source Type</label>
                <select
                  value={newSource.type}
                  onChange={(e) => setNewSource(prev => ({ ...prev, type: e.target.value }))}
                  className="input"
                >
                  <option value="file">File</option>
                  <option value="database">Database</option>
                  <option value="api">API</option>
                </select>
              </div>

              <div className="form-group">
                <label>Configuration</label>
                <textarea
                  value={JSON.stringify(newSource.config, null, 2)}
                  onChange={(e) => {
                    try {
                      const config = JSON.parse(e.target.value);
                      setNewSource(prev => ({ ...prev, config }));
                    } catch (error) {
                      // Invalid JSON, keep the text for editing
                    }
                  }}
                  placeholder="Enter configuration as JSON"
                  className="input"
                  rows={6}
                />
              </div>

              <div className="modal-actions">
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setShowAddForm(false)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn btn-primary"
                >
                  Add Source
                </button>
              </div>
            </form>
          </motion.div>
        </motion.div>
      )}
    </div>
  );
};

export default DataSources;
