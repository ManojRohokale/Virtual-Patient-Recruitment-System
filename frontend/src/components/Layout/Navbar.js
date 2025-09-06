import React from 'react';
import { FaBars, FaFlask, FaBell, FaUser } from 'react-icons/fa';

const Navbar = ({ onMenuToggle }) => {
  return (
    <nav className="navbar">
      <div className="navbar-left">
        <button className="menu-toggle" onClick={onMenuToggle}>
          <FaBars />
        </button>
        <div className="navbar-brand">
          <div className="brand-icon">
            <FaFlask />
          </div>
          <span className="brand-text">Virtual Patient Recruitment</span>
        </div>
      </div>
      
      <div className="navbar-actions">
        <button className="nav-btn">
          <FaBell />
          <span className="notification-badge">3</span>
        </button>
        <button className="nav-btn user-btn">
          <FaUser />
          <span>Admin</span>
        </button>
      </div>
    </nav>
  );
};

export default Navbar;