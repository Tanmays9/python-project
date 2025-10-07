import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { motion } from 'framer-motion';
import Header from './components/Header';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import QueryInterface from './pages/QueryInterface';
import Analytics from './pages/Analytics';
import DataSources from './pages/DataSources';
import Settings from './pages/Settings';
import './App.css';

function App() {
  return (
    <div className="app">
      <Header />
      <div className="app-content">
        <Sidebar />
        <main className="main-content">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/query" element={<QueryInterface />} />
              <Route path="/analytics" element={<Analytics />} />
              <Route path="/sources" element={<DataSources />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </motion.div>
        </main>
      </div>
    </div>
  );
}

export default App;
