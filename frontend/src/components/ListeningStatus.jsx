import { CheckCircle, XCircle, Loader2 } from 'lucide-react';

const ListeningStatus = ({ status, isConnected, listeningDuration }) => {
  const getStatusConfig = () => {
    switch (status) {
      case 'IDLE':
        return {
          icon: <CheckCircle className="w-5 h-5 text-gray-400" />,
          text: 'Prêt',
          bgColor: 'bg-gray-50',
          textColor: 'text-gray-600',
          borderColor: 'border-gray-200'
        };
      case 'CONNECTING':
        return {
          icon: <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />,
          text: 'Connexion...',
          bgColor: 'bg-blue-50',
          textColor: 'text-blue-600',
          borderColor: 'border-blue-200'
        };
      case 'LISTENING':
        return {
          icon: <CheckCircle className="w-5 h-5 text-green-500" />,
          text: 'En écoute',
          bgColor: 'bg-green-50',
          textColor: 'text-green-600',
          borderColor: 'border-green-200'
        };
      case 'ERROR':
        return {
          icon: <XCircle className="w-5 h-5 text-red-500" />,
          text: 'Erreur',
          bgColor: 'bg-red-50',
          textColor: 'text-red-600',
          borderColor: 'border-red-200'
        };
      default:
        return {
          icon: <CheckCircle className="w-5 h-5 text-gray-400" />,
          text: 'Inconnu',
          bgColor: 'bg-gray-50',
          textColor: 'text-gray-600',
          borderColor: 'border-gray-200'
        };
    }
  };

  const config = getStatusConfig();

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="flex items-center space-x-6">
      <div className={`flex items-center space-x-2 px-4 py-2 rounded-lg border ${config.bgColor} ${config.borderColor}`}>
        {config.icon}
        <span className={`text-sm font-medium ${config.textColor}`}>
          {config.text}
        </span>
      </div>

      {isConnected && (
        <div className="flex items-center space-x-2 px-4 py-2 rounded-lg border bg-purple-50 border-purple-200">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
          <span className="text-sm text-purple-600">
            Connecté
          </span>
        </div>
      )}

      {status === 'LISTENING' && (
        <div className="flex items-center space-x-2 px-4 py-2 rounded-lg border bg-blue-50 border-blue-200">
          <span className="text-sm text-blue-600">
            {formatDuration(listeningDuration)}
          </span>
        </div>
      )}
    </div>
  );
};

export default ListeningStatus;
