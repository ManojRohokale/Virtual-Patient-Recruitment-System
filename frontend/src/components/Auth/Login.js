// src/components/Auth/Login.js

import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FaEnvelope, FaLock } from 'react-icons/fa';
import styles from './AuthForm.module.css';
import toast from 'react-hot-toast';

const Login = () => {
  const [formData, setFormData] = useState({
    email: '',
    password: '',
  });

  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

 // src/Auth/Login.js

const handleSubmit = async (e) => {
  e.preventDefault();
  // --- API Call Placeholder ---
  
  console.log('Login form submitted:', formData);
  toast.success('Login successful! Redirecting...');
  
  // Save a dummy token to remember the user
  localStorage.setItem('authToken', 'dummy-token-12345'); 
  
  navigate('/dashboard'); 
};

  return (
    <div className={styles.authContainer}>
      <div className={`${styles.authCard} ${styles.fadeIn}`}>
        <h2 className={styles.title}>Welcome Back</h2>
        <p className={styles.subtitle}>Please enter your credentials to log in.</p>
        
        <form onSubmit={handleSubmit}>
          <div className={styles.inputGroup}>
            <FaEnvelope className={styles.inputIcon} />
            <input
              type="email"
              name="email"
              placeholder="Email Address"
              value={formData.email}
              onChange={handleChange}
              required
            />
          </div>
          <div className={styles.inputGroup}>
            <FaLock className={styles.inputIcon} />
            <input
              type="password"
              name="password"
              placeholder="Password"
              value={formData.password}
              onChange={handleChange}
              required
            />
          </div>
          <button type="submit" className={styles.submitButton}>
            Log In
          </button>
        </form>

        <p className={styles.redirectText}>
          Don't have an account? <Link to="/register">Sign Up</Link>
        </p>
      </div>
    </div>
  );
};

export default Login;