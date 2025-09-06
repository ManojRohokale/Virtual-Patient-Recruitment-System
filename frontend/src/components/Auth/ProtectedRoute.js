// src/components/Auth/ProtectedRoute.js

import React from 'react';
import { Navigate, Outlet } from 'react-router-dom';

const ProtectedRoute = () => {
  // Check for the authentication token in localStorage
  const isAuthenticated = localStorage.getItem('authToken');

  // If authenticated, render the child routes (e.g., Dashboard).
  // Otherwise, redirect to the login page.
  return isAuthenticated ? <Outlet /> : <Navigate to="/login" />;
};

export default ProtectedRoute;