// src/App.js

import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';

// --- Layouts and Authentication ---
import Layout from './components/Layout/Layout';
import ProtectedRoute from './components/Auth/ProtectedRoute';

// --- Page Components ---
import Login from './components/Auth/Login';
import Register from './components/Auth/Register';
import Dashboard from './components/Dashboard/Dashboard';
import PatientApplication from './components/PatientForm/PatientApplication';
import BulkUpload from './components/OrganizationUpload/BulkUpload';
import Analytics from './components/Analytics/Analytics';

// --- Global Styles ---
import './styles/App.css';

function App() {
  return (
    <>
      <Router>
        <Routes>
          {/* Public Routes - No Layout */}
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/" element={<Navigate to="/login" replace />} />

          {/* Protected Routes - This is the corrected structure */}
          <Route element={<ProtectedRoute />}>
            <Route element={<Layout />}>
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/patient-application" element={<PatientApplication />} />
              <Route path="/bulk-upload" element={<BulkUpload />} />
              <Route path="/analytics" element={<Analytics />} />
            </Route>
          </Route>
          
          {/* Fallback for any other route */}
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </Router>
      
      {/* Toaster notifications remain global */}
      <Toaster 
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            background: '#363636',
            color: '#fff',
          },
          success: {
            duration: 3000,
          },
        }}
      />
    </>
  );
}

export default App;