import { useLiveAudio } from '../hooks/useLiveAudio';
import MicrophoneButton from '../components/MicrophoneButton';
import ListeningStatus from '../components/ListeningStatus';
import AudioVisualizer from '../components/AudioVisualizer';
import LivePredictions from '../components/LivePredictions';
import LiveAlerts from '../components/LiveAlerts';
import { AlertCircle } from 'lucide-react';

const LiveListening = () => {
  const {
    status,
    isConnected,
    isListening,
    predictions,
    alerts,
    error,
    listeningDuration,
    startListening,
    stopListening,
    clearError
  } = useLiveAudio();

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Écoute en Direct</h1>
        <p className="text-gray-600">Analysez l'audio de votre microphone en temps réel</p>
      </div>

      {/* Status Bar */}
      <div className="card p-4 mb-6">
        <ListeningStatus
          status={status}
          isConnected={isConnected}
          listeningDuration={listeningDuration}
        />
      </div>

      {/* Control Panel */}
      <div className="card p-6 mb-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-6">
          Contrôle du Microphone
        </h2>

        <div className="flex flex-col items-center space-y-6">
          <MicrophoneButton
            isListening={isListening}
            onStart={startListening}
            onStop={stopListening}
            disabled={status === 'CONNECTING'}
          />

          <div className="text-center">
            <p className={`text-xl font-semibold ${isListening ? 'text-red-600' : 'text-gray-700'}`}>
              {isListening ? 'En écoute...' : 'Démarrer l\'écoute'}
            </p>
            <p className="text-sm text-gray-500 mt-1">
              {isListening ? 'Cliquez pour arrêter' : 'Cliquez pour commencer'}
            </p>
          </div>

          {error && (
            <div className="w-full p-4 bg-red-50 border border-red-200 rounded-xl flex items-center space-x-3">
              <AlertCircle className="w-5 h-5 text-red-500 flex-shrink-0" />
              <div className="flex-1">
                <p className="text-red-700 font-medium">Erreur</p>
                <p className="text-red-600 text-sm mt-1">{error}</p>
              </div>
              <button
                onClick={clearError}
                className="text-sm text-red-600 hover:text-red-800 underline"
              >
                Fermer
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Audio Visualizer */}
      {isListening && (
        <div className="card p-6 mb-6 fade-in">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            Visualisation Audio
          </h2>
          <AudioVisualizer isListening={isListening} />
        </div>
      )}

      {/* Predictions and Alerts */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card p-6">
          <LivePredictions predictions={predictions} />
        </div>
        <div className="card p-6">
          <LiveAlerts alerts={alerts} />
        </div>
      </div>
    </div>
  );
};

export default LiveListening;
