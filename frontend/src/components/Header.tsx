import React from 'react';
import { Brain, Menu, X } from 'lucide-react';
import { motion } from 'framer-motion';

interface HeaderProps {
  onMenuToggle?: () => void;
  isMenuOpen?: boolean;
}

const Header: React.FC<HeaderProps> = ({ onMenuToggle, isMenuOpen }) => {
  return (
    <motion.header 
      className="header"
      initial={{ y: -100 }}
      animate={{ y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className="container">
        <div className="header-content">
          <div className="header-left">
            <button 
              className="menu-toggle"
              onClick={onMenuToggle}
              aria-label="Toggle menu"
            >
              {isMenuOpen ? <X size={24} /> : <Menu size={24} />}
            </button>
            <div className="logo">
              <Brain size={32} className="logo-icon" />
              <div className="logo-text">
                <h1>GenAI Assistant</h1>
                <p>Knowledge Assistant</p>
              </div>
            </div>
          </div>
          
          <div className="header-right">
            <div className="status-indicator">
              <div className="status-dot online"></div>
              <span>Online</span>
            </div>
          </div>
        </div>
      </div>
    </motion.header>
  );
};

export default Header;
