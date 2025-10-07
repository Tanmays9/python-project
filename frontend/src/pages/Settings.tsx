import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  Settings, 
  Save, 
  RefreshCw, 
  Key, 
  Database, 
  Globe,
  Bell,
  Shield,
  Palette
} from 'lucide-react';
import toast from 'react-hot-toast';

const Settings: React.FC = () => {
  const [settings, setSettings] = useState({
    openaiApiKey: '',
    mcpServerUrl: 'http://localhost:8001',
    cacheEnabled: true,
    cacheTtl: 3600,
    maxQueryLength: 1000,
    notifications: {
      queryCompleted: true,
      errors: true,
      systemUpdates: false,
    },
    theme: 'light',
    language: 'en',
  });

  const [loading, setLoading] = useState(false);

  const handleSave = async () => {
    setLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      toast.success('Settings saved successfully');
    } catch (error) {
      toast.error('Failed to save settings');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setSettings({
      openaiApiKey: '',
      mcpServerUrl: 'http://localhost:8001',
      cacheEnabled: true,
      cacheTtl: 3600,
      maxQueryLength: 1000,
      notifications: {
        queryCompleted: true,
        errors: true,
        systemUpdates: false,
      },
      theme: 'light',
      language: 'en',
    });
    toast.success('Settings reset to defaults');
  };

  const updateSetting = (key: string, value: any) => {
    setSettings(prev => ({
      ...prev,
      [key]: value,
    }));
  };

  const updateNotificationSetting = (key: string, value: boolean) => {
    setSettings(prev => ({
      ...prev,
      notifications: {
        ...prev.notifications,
        [key]: value,
      },
    }));
  };

  return (
    <div className="settings">
      <div className="container">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="settings-header">
            <h1>Settings</h1>
            <p>Configure your AI Knowledge Assistant</p>
          </div>

          <div className="settings-content">
            <motion.div
              className="settings-section"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.1 }}
            >
              <div className="section-header">
                <Key size={20} />
                <h3>API Configuration</h3>
              </div>
              <div className="section-content">
                <div className="form-group">
                  <label>OpenAI API Key</label>
                  <input
                    type="password"
                    value={settings.openaiApiKey}
                    onChange={(e) => updateSetting('openaiApiKey', e.target.value)}
                    placeholder="Enter your OpenAI API key"
                    className="input"
                  />
                  <small>Required for AI functionality</small>
                </div>

                <div className="form-group">
                  <label>MCP Server URL</label>
                  <input
                    type="url"
                    value={settings.mcpServerUrl}
                    onChange={(e) => updateSetting('mcpServerUrl', e.target.value)}
                    placeholder="http://localhost:8001"
                    className="input"
                  />
                  <small>URL of the Model Context Protocol server</small>
                </div>
              </div>
            </motion.div>

            <motion.div
              className="settings-section"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2 }}
            >
              <div className="section-header">
                <Database size={20} />
                <h3>Performance Settings</h3>
              </div>
              <div className="section-content">
                <div className="form-group">
                  <label className="checkbox-label">
                    <input
                      type="checkbox"
                      checked={settings.cacheEnabled}
                      onChange={(e) => updateSetting('cacheEnabled', e.target.checked)}
                    />
                    <span>Enable Caching</span>
                  </label>
                  <small>Cache query results for faster responses</small>
                </div>

                <div className="form-group">
                  <label>Cache TTL (seconds)</label>
                  <input
                    type="number"
                    value={settings.cacheTtl}
                    onChange={(e) => updateSetting('cacheTtl', parseInt(e.target.value))}
                    min="60"
                    max="86400"
                    className="input"
                  />
                  <small>Time to live for cached results</small>
                </div>

                <div className="form-group">
                  <label>Max Query Length</label>
                  <input
                    type="number"
                    value={settings.maxQueryLength}
                    onChange={(e) => updateSetting('maxQueryLength', parseInt(e.target.value))}
                    min="100"
                    max="5000"
                    className="input"
                  />
                  <small>Maximum characters allowed in queries</small>
                </div>
              </div>
            </motion.div>

            <motion.div
              className="settings-section"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.3 }}
            >
              <div className="section-header">
                <Bell size={20} />
                <h3>Notifications</h3>
              </div>
              <div className="section-content">
                <div className="form-group">
                  <label className="checkbox-label">
                    <input
                      type="checkbox"
                      checked={settings.notifications.queryCompleted}
                      onChange={(e) => updateNotificationSetting('queryCompleted', e.target.checked)}
                    />
                    <span>Query Completed</span>
                  </label>
                  <small>Notify when queries are processed</small>
                </div>

                <div className="form-group">
                  <label className="checkbox-label">
                    <input
                      type="checkbox"
                      checked={settings.notifications.errors}
                      onChange={(e) => updateNotificationSetting('errors', e.target.checked)}
                    />
                    <span>Error Notifications</span>
                  </label>
                  <small>Notify about system errors</small>
                </div>

                <div className="form-group">
                  <label className="checkbox-label">
                    <input
                      type="checkbox"
                      checked={settings.notifications.systemUpdates}
                      onChange={(e) => updateNotificationSetting('systemUpdates', e.target.checked)}
                    />
                    <span>System Updates</span>
                  </label>
                  <small>Notify about system updates and maintenance</small>
                </div>
              </div>
            </motion.div>

            <motion.div
              className="settings-section"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.4 }}
            >
              <div className="section-header">
                <Palette size={20} />
                <h3>Appearance</h3>
              </div>
              <div className="section-content">
                <div className="form-group">
                  <label>Theme</label>
                  <select
                    value={settings.theme}
                    onChange={(e) => updateSetting('theme', e.target.value)}
                    className="input"
                  >
                    <option value="light">Light</option>
                    <option value="dark">Dark</option>
                    <option value="auto">Auto</option>
                  </select>
                  <small>Choose your preferred theme</small>
                </div>

                <div className="form-group">
                  <label>Language</label>
                  <select
                    value={settings.language}
                    onChange={(e) => updateSetting('language', e.target.value)}
                    className="input"
                  >
                    <option value="en">English</option>
                    <option value="es">Spanish</option>
                    <option value="fr">French</option>
                    <option value="de">German</option>
                  </select>
                  <small>Interface language</small>
                </div>
              </div>
            </motion.div>

            <motion.div
              className="settings-actions"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5 }}
            >
              <button
                className="btn btn-secondary"
                onClick={handleReset}
                disabled={loading}
              >
                <RefreshCw size={16} />
                Reset to Defaults
              </button>
              <button
                className="btn btn-primary"
                onClick={handleSave}
                disabled={loading}
              >
                {loading ? (
                  <>
                    <div className="spinner"></div>
                    Saving...
                  </>
                ) : (
                  <>
                    <Save size={16} />
                    Save Settings
                  </>
                )}
              </button>
            </motion.div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default Settings;
