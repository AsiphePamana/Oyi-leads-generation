import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams, Link } from 'react-router-dom';
import { CheckCircle, XCircle, Loader2 } from 'lucide-react';
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const VerifyEmail: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [status, setStatus] = useState<'verifying' | 'success' | 'error'>('verifying');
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
        
        const response = await axios.post(`${API_BASE_URL}/api/v1/users/verify-email`, { token });

        console.log('Verification successful:', response.data);

        // Store the access token (after email verification)
        if (response.data.access_token) {
          localStorage.setItem('access_token', response.data.access_token);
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

      } catch (error: any) {
        console.error('Verification error:', error);
        console.error('Error response:', error.response?.data);
        console.error('Error status:', error.response?.status);
        
        setStatus('error');
        
        if (error.response) {
          const errorDetail = error.response.data.detail || 'Verification failed. Please try again.';
          
          if (error.response.status === 404) {
            // Token not found in database - could be invalid or already used
            console.error('Token not found. Possible reasons: invalid token, already verified, or expired and cleaned up');
            setMessage(`Verification link is invalid. ${errorDetail}`);
          } else if (error.response.status === 400) {
            // Token expired
            setMessage('Verification link has expired. Please request a new one.');
          } else {
            // Other errors - show backend message
            setMessage(errorDetail);
          }
        } else if (error.request) {
          // Request made but no response
          setMessage('Unable to connect to server. Please check your internet connection and try again.');
        } else {
          // Something else happened
          setMessage('An unexpected error occurred. Please try again later.');
        }
      }
    };

    verifyEmail();
  }, [searchParams, navigate]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 relative overflow-hidden">
      {/* Animated background */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-purple-500 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob"></div>
        <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-blue-500 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob animation-delay-2000"></div>
      </div>

      <div className="w-full max-w-md px-8 relative z-10">
        <div className="bg-slate-800/50 backdrop-blur-xl rounded-3xl shadow-2xl border border-slate-700/50 p-8">
          {/* Icon */}
          <div className="flex justify-center mb-6">
            {status === 'verifying' && (
              <div className="relative">
                <Loader2 className="w-16 h-16 text-blue-500 animate-spin" />
              </div>
            )}
            
            {status === 'success' && (
              <div className="bg-green-500/20 p-6 rounded-full border-4 border-green-500">
                <CheckCircle className="w-12 h-12 text-green-400" />
              </div>
            )}
            
            {status === 'error' && (
              <div className="bg-red-500/20 p-6 rounded-full border-4 border-red-500">
                <XCircle className="w-12 h-12 text-red-400" />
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
                className="block w-full bg-blue-600 hover:bg-blue-700 text-white text-center font-medium py-3 rounded-xl transition-colors"
              >
                Go to Login
              </Link>
              <Link 
                to="/register" 
                className="block w-full border border-slate-600 text-gray-300 text-center font-medium py-3 rounded-xl hover:bg-slate-700/50 transition-colors"
              >
                Create New Account
              </Link>
            </div>
          )}

          {status === 'success' && (
            <div className="flex items-center justify-center text-gray-400 text-sm">
              <Loader2 className="animate-spin h-4 w-4 mr-2" />
              Redirecting...
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default VerifyEmail;
