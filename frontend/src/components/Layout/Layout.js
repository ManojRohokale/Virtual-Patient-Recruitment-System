// src/components/Layout/Layout.js

import React, { useState } from 'react';
import { useLocation, Outlet } from 'react-router-dom'; // <-- 1. IMPORT Outlet
import Navbar from './Navbar';
import Sidebar from './Sidebar';

const Layout = () => { // <-- 2. REMOVE children from props
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const location = useLocation();

  const toggleSidebar = () => {
    setSidebarOpen(!sidebarOpen);
  };

  const closeSidebar = () => {
    setSidebarOpen(false);
  };

  return (
    <div className="layout">
      <Navbar onMenuToggle={toggleSidebar} />
      <div className="layout-content">
        <Sidebar 
          isOpen={sidebarOpen} 
          onClose={closeSidebar} 
          currentPath={location.pathname}
        />
        <main className={`main-content ${sidebarOpen ? '' : 'expanded'}`}>
          <div className="content-wrapper">
            <Outlet /> {/* <-- 3. USE Outlet instead of children */}
          </div>
        </main>
      </div>
    </div>
  );
};

export default Layout;