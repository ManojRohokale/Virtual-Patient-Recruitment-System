import React from 'react';
import { Link } from 'react-router-dom';
import { 
  FaHome, // <-- UPDATED ICON
  FaUser, 
  FaUpload, 
  FaChartBar 
} from 'react-icons/fa';

const Sidebar = ({ isOpen, onClose, currentPath }) => {
  const menuItems = [
    { path: '/dashboard', icon: FaHome, label: 'Home' }, // <-- UPDATED ICON
    { path: '/patient-application', icon: FaUser, label: 'Patient Application' },
    { path: '/bulk-upload', icon: FaUpload, label: 'Bulk Upload' },
    { path: '/analytics', icon: FaChartBar, label: 'Analytics' }
  ];

  const handleLinkClick = () => {
    onClose();
  };

  return (
    <>
      {isOpen && <div className="sidebar-overlay" onClick={onClose}></div>}
      <aside className={`sidebar ${isOpen ? 'open' : ''}`}>
        <nav className="sidebar-menu">
          {menuItems.map((item) => {
            const IconComponent = item.icon;
            const isActive = currentPath === item.path;
            
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`menu-item ${isActive ? 'active' : ''}`}
                onClick={handleLinkClick}
              >
                <div className="menu-icon">
                  <IconComponent />
                </div>
                <div className="menu-content">
                  <span className="menu-label">{item.label}</span>
                  <span className="menu-description">{item.description}</span>
                </div>
              </Link>
            );
          })}
        </nav>
      </aside>
    </>
  );
};

export default Sidebar;