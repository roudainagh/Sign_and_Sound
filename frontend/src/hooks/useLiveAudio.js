/**
 * React hook for managing live audio listening
 */

import { useState, useEffect, useCallback, useRef } from 'react';
import { getLiveAudioService } from '../services/liveAudioService';

export const useLiveAudio = () => {
  const [status, setStatus] = useState('IDLE'); // IDLE, CONNECTING, LISTENING, ERROR
  const [isConnected, setIsConnected] = useState(false);
  const [predictions, setPredictions] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [error, setError] = useState(null);
  const [listeningDuration, setListeningDuration] = useState(0);
  
  const serviceRef = useRef(null);
  const timerRef = useRef(null);

  useEffect(() => {
    // Initialize service
    serviceRef.current = getLiveAudioService();

    // Set up listeners
    serviceRef.current.setListeners({
      onConnected: () => {
        setIsConnected(true);
        setStatus('CONNECTED');
      },
      onDisconnected: () => {
        setIsConnected(false);
        setStatus('DISCONNECTED');
      },
      onPrediction: (prediction) => {
        setPredictions(prev => [...prev.slice(-9), prediction]);
      },
      onAlert: (alert) => {
        setAlerts(prev => [...prev.slice(-4), alert]);
      },
      onError: (errorMessage) => {
        setError(errorMessage);
        setStatus('ERROR');
      },
      onStatusChange: (newStatus) => {
        setStatus(newStatus);
      }
    });

    return () => {
      serviceRef.current?.cleanup();
    };
  }, []);

  // Timer for listening duration
  useEffect(() => {
    if (status === 'LISTENING') {
      timerRef.current = setInterval(() => {
        setListeningDuration(prev => prev + 1);
      }, 1000);
    } else {
      if (timerRef.current) {
        clearInterval(timerRef.current);
        timerRef.current = null;
      }
    }

    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    };
  }, [status]);

  const startListening = useCallback(async () => {
    try {
      setError(null);
      setStatus('CONNECTING');

      // Connect to WebSocket
      await serviceRef.current.connect();

      // Start microphone capture
      await serviceRef.current.startListening();

      setListeningDuration(0);
    } catch (err) {
      setError(err.message || 'Failed to start listening');
      setStatus('ERROR');
    }
  }, []);

  const stopListening = useCallback(() => {
    serviceRef.current?.stopListening();
    setListeningDuration(0);
  }, []);

  const resetAlerts = useCallback(() => {
    setAlerts([]);
  }, []);

  const clearError = useCallback(() => {
    setError(null);
    if (status === 'ERROR') {
      setStatus('IDLE');
    }
  }, [status]);

  return {
    status,
    isConnected,
    isListening: status === 'LISTENING',
    predictions,
    alerts,
    error,
    listeningDuration,
    startListening,
    stopListening,
    resetAlerts,
    clearError
  };
};
