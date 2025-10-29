import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams, Link } from 'react-router-dom';
import api from '../services/api';

const VerifyEmailPage = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [status, setStatus] = useState('verifying'); // verifying, success, error
  const [message, setMessage] = useState('Verifying your email address...');

  useEffect(() => {
    const verifyEmail = async () => {
      const token = searchParams.get('token');

      if (!token) {
        setStatus('error');
        setMessage('Invalid verification link. No token provided.');
        return;
      }

      try {
        console.log('Verifying email with token:', token.substring(0, 10) + '...');
        
        const response = await api.post('/api/v1/users/verify-email', { token });

        console.log('Verification successful:', response.data);

        // NOW store the access token (after email verification)
        if (response.data.access_token) {
          localStorage.setItem('token', response.data.access_token);
          localStorage.setItem('tokenType', response.data.token_type || 'bearer');
        }
        
        // Store user data
        if (response.data.user) {
          localStorage.setItem('user', JSON.stringify(response.data.user));
        }

        setStatus('success');
        setMessage('Email verified successfully! Redirecting to dashboard...');

        // Redirect to dashboard after 2 seconds
        setTimeout(() => {
          navigate('/dashboard');
        }, 2000);

      } catch (error) {
        console.error('Verification error:', error);
        
        setStatus('error');
        
        if (error.response) {
          if (error.response.status === 404) {
            setMessage('Invalid verification link. The token may have already been used.');
          } else if (error.response.status === 400) {
            setMessage('Verification link has expired. Please request a new one.');
          } else {
            setMessage(error.response.data.detail || 'Verification failed. Please try again.');
          }
        } else {
          setMessage('Unable to connect to server. Please check your internet connection.');
        }
      }
    };

    verifyEmail();
  }, [searchParams, navigate]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-purple-900 via-purple-800 to-purple-900">
      <div className="w-full max-w-md px-8">
        <div className="bg-white/10 backdrop-blur-lg rounded-lg shadow-xl p-8 border border-white/20">
          {/* Icon */}
          <div className="flex justify-center mb-6">
            {status === 'verifying' && (
              <div className="relative">
                <div className="animate-spin">
                  <svg className="w-16 h-16 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                  </svg>
                </div>
              </div>
            )}
            
            {status === 'success' && (
              <div className="bg-green-500 p-6 rounded-full">
                <svg className="w-12 h-12 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              </div>
            )}
            
            {status === 'error' && (
              <div className="bg-red-500 p-6 rounded-full">
                <svg className="w-12 h-12 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </div>
            )}
          </div>

          {/* Message */}
          <h1 className={`text-2xl font-bold text-center mb-4 ${
            status === 'success' ? 'text-green-400' : 
            status === 'error' ? 'text-red-400' : 
            'text-white'
          }`}>
            {status === 'verifying' && 'Verifying Email'}
            {status === 'success' && 'Verification Successful!'}
            {status === 'error' && 'Verification Failed'}
          </h1>

          <p className="text-gray-300 text-center mb-6">{message}</p>

          {/* Actions */}
          {status === 'error' && (
            <div className="space-y-3">
              <Link 
                to="/login" 
                className="block w-full bg-blue-500 hover:bg-blue-600 text-white text-center font-medium py-3 rounded-lg transition-colors"
              >
                Go to Login
              </Link>
              <Link 
                to="/signup" 
                className="block w-full border border-white/20 text-white text-center font-medium py-3 rounded-lg hover:bg-white/10 transition-colors"
              >
                Create New Account
              </Link>
            </div>
          )}

          {status === 'success' && (
            <div className="flex items-center justify-center text-gray-400 text-sm">
              <svg className="animate-spin h-4 w-4 mr-2" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Redirecting...
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default VerifyEmailPage;
