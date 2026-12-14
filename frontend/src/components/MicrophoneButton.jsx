import { Mic, MicOff } from 'lucide-react';

const MicrophoneButton = ({ isListening, onStart, onStop, disabled }) => {
  return (
    <button
      onClick={isListening ? onStop : onStart}
      disabled={disabled}
      className={`w-32 h-32 rounded-full flex items-center justify-center transition-all duration-300 ${
        isListening
          ? 'bg-gradient-to-br from-red-500 to-red-600 hover:from-red-600 hover:to-red-700 shadow-lg shadow-red-500/30'
          : 'bg-gradient-to-br from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 shadow-lg shadow-green-500/30'
      } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
    >
      {isListening ? (
        <MicOff className="w-16 h-16 text-white" />
      ) : (
        <Mic className="w-16 h-16 text-white" />
      )}
    </button>
  );
};

export default MicrophoneButton;
