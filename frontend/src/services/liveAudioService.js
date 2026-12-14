/**
 * Service for managing live audio streaming via WebSocket.
 *
 * Protocol:
 * - Audio: binary PCM16 little-endian mono @ 16 kHz
 * - Control: JSON {"type": "START"|"STOP"|"ping"}
 * - Server -> client: JSON {"type": "connected"|"analysis_result"|"alert"|"status"|"error"}
 */

const TARGET_SAMPLE_RATE = 16000;
const CHUNK_SECONDS = 5;

class LiveAudioService {
  constructor() {
    this.ws = null;
    this.audioContext = null;
    this.audioWorklet = null;
    this.audioSource = null;
    this.gainNode = null;
    this.mediaStream = null;
    this.audioBuffer = [];
    this.samplesPerChunk = TARGET_SAMPLE_RATE * CHUNK_SECONDS;
    this.isConnected = false;
    this.isListening = false;
    this.listeners = {
      onConnected: null,
      onDisconnected: null,
      onPrediction: null,
      onAlert: null,
      onError: null,
      onStatusChange: null
    };
  }

  setListeners(listeners) {
    this.listeners = { ...this.listeners, ...listeners };
  }

  async connect() {
    const wsUrl = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws/audio';

    return new Promise((resolve, reject) => {
      try {
        this.ws = new WebSocket(wsUrl);

        this.ws.onopen = () => {
          console.log('WebSocket connected');
          this.isConnected = true;
          this.listeners.onConnected?.();
          this.listeners.onStatusChange?.('CONNECTED');
          // Inform backend that streaming starts
          this.sendControl({ type: 'START' });
          resolve();
        };

        this.ws.onmessage = (event) => {
          try {
            const message = JSON.parse(event.data);
            this.handleMessage(message);
          } catch (error) {
            console.error('Error parsing WebSocket message:', error);
          }
        };

        this.ws.onerror = (error) => {
          console.error('WebSocket error:', error);
          this.listeners.onError?.('WebSocket connection error');
          reject(error);
        };

        this.ws.onclose = () => {
          console.log('WebSocket disconnected');
          this.isConnected = false;
          this.listeners.onDisconnected?.();
          this.listeners.onStatusChange?.('DISCONNECTED');
        };

        setTimeout(() => {
          if (!this.isConnected) {
            reject(new Error('WebSocket connection timeout'));
          }
        }, 5000);
      } catch (error) {
        reject(error);
      }
    });
  }

  handleMessage(message) {
    switch (message.type) {
      case 'connected':
        console.log('Session ID:', message.session_id);
        break;
      case 'analysis_result':
        this.listeners.onPrediction?.(message);
        break;
      case 'alert':
        this.listeners.onAlert?.(message.alert);
        break;
      case 'error':
        this.listeners.onError?.(message.message);
        break;
      case 'status':
        this.listeners.onStatusChange?.(message.state);
        break;
      default:
        console.log('Unknown message type:', message.type);
    }
  }

  sendControl(obj) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(obj));
    }
  }

  async startListening() {
    try {
      this.mediaStream = await navigator.mediaDevices.getUserMedia({
        audio: {
          channelCount: 1,
          echoCancellation: false,
          noiseSuppression: false
        }
      });

      // AudioContext may run at 44100/48000 Hz; resampling happens in processAudioData
      this.audioContext = new (window.AudioContext || window.webkitAudioContext)();

      if (this.audioContext.state === 'suspended') {
        await this.audioContext.resume();
      }

      await this.audioContext.audioWorklet.addModule('/audio-processor.js');

      this.audioSource = this.audioContext.createMediaStreamSource(this.mediaStream);

      if (typeof AudioWorkletNode === 'undefined') {
        throw new Error('AudioWorklet non supporté par ce navigateur. Utilisez Chrome, Edge ou Firefox récent.');
      }
      this.audioWorklet = new AudioWorkletNode(this.audioContext, 'audio-processor', {
        outputChannelCount: [1]
      });

      // Zero-gain node: process audio without playing it through speakers
      this.gainNode = this.audioContext.createGain();
      this.gainNode.gain.value = 0;

      this.audioSource.connect(this.audioWorklet);
      this.audioWorklet.connect(this.gainNode);
      this.gainNode.connect(this.audioContext.destination);

      this.audioWorklet.port.onmessage = (event) => {
        if (event.data.type === 'AUDIO_DATA' && this.isListening) {
          this.processAudioData(event.data.audioData, event.data.sampleRate);
        }
      };

      this.inputSampleRate = this.audioContext.sampleRate;
      this.isListening = true;
      this.listeners.onStatusChange?.('LISTENING');
      console.log(`Audio capture started @ ${this.inputSampleRate} Hz`);
    } catch (error) {
      console.error('Error starting microphone:', error);
      this.listeners.onError?.(error.message);
      throw error;
    }
  }

  /**
   * Resample Float32 audio from inputSampleRate to 16 kHz (linear interpolation).
   */
  resample(input, fromRate, toRate) {
    if (fromRate === toRate) return input;
    const ratio = fromRate / toRate;
    const outLength = Math.floor(input.length / ratio);
    const output = new Float32Array(outLength);
    for (let i = 0; i < outLength; i++) {
      const srcIndex = i * ratio;
      const idx = Math.floor(srcIndex);
      const frac = srcIndex - idx;
      const s0 = input[idx] || 0;
      const s1 = input[idx + 1] || s0;
      output[i] = s0 + (s1 - s0) * frac;
    }
    return output;
  }

  processAudioData(audioData, sampleRate) {
    const resampled = this.resample(audioData, sampleRate || this.inputSampleRate, TARGET_SAMPLE_RATE);

    for (let i = 0; i < resampled.length; i++) {
      this.audioBuffer.push(resampled[i]);
    }

    while (this.audioBuffer.length >= this.samplesPerChunk) {
      const chunk = this.audioBuffer.slice(0, this.samplesPerChunk);
      this.audioBuffer = this.audioBuffer.slice(this.samplesPerChunk);
      this.sendAudioChunk(chunk);
    }
  }

  sendAudioChunk(chunk) {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return;

    try {
      const pcm16 = this.floatToPCM16(chunk);
      this.ws.send(pcm16);
      console.log('Sent audio chunk:', pcm16.byteLength, 'bytes');
    } catch (error) {
      console.error('Error sending audio chunk:', error);
    }
  }

  floatToPCM16(float32Array) {
    const pcm16 = new Int16Array(float32Array.length);
    for (let i = 0; i < float32Array.length; i++) {
      const s = Math.max(-1, Math.min(1, float32Array[i]));
      pcm16[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
    }
    return pcm16.buffer;
  }

  stopListening() {
    this.sendControl({ type: 'STOP' });
    this.isListening = false;

    if (this.audioSource) {
      this.audioSource.disconnect();
      this.audioSource = null;
    }
    if (this.audioWorklet) {
      this.audioWorklet.disconnect();
      this.audioWorklet = null;
    }
    if (this.gainNode) {
      this.gainNode.disconnect();
      this.gainNode = null;
    }
    if (this.mediaStream) {
      this.mediaStream.getTracks().forEach(track => track.stop());
      this.mediaStream = null;
    }
    if (this.audioContext) {
      this.audioContext.close();
      this.audioContext = null;
    }

    this.audioBuffer = [];
    this.listeners.onStatusChange?.('IDLE');
    console.log('Audio capture stopped');
  }

  disconnect() {
    this.sendControl({ type: 'STOP' });
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.isConnected = false;
  }

  cleanup() {
    this.stopListening();
    this.disconnect();
  }
}

let instance = null;

export const getLiveAudioService = () => {
  if (!instance) {
    instance = new LiveAudioService();
  }
  return instance;
};
