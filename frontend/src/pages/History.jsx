import { useHistory } from '../hooks/useApi';
import { 
  Clock, 
  FileAudio, 
  Activity, 
  AlertTriangle,
  Calendar
} from 'lucide-react';

const History = () => {
  const { history, loading, error } = useHistory();

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Historique des Analyses</h1>
        <p className="text-gray-600">Consultez toutes les analyses audio effectuées</p>
      </div>

      <div className="card p-6">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-xl font-semibold text-gray-900 flex items-center space-x-2">
            <Clock className="w-5 h-5 text-purple-500" />
            <span>Analyses précédentes ({history.length})</span>
          </h2>
        </div>

        {loading ? (
          <div className="animate-pulse space-y-4">
            {[1, 2, 3, 4, 5].map(i => (
              <div key={i} className="h-28 bg-gray-200 rounded-xl"></div>
            ))}
          </div>
        ) : error ? (
          <div className="p-6 bg-red-50 border border-red-200 rounded-xl flex items-center space-x-3">
            <AlertTriangle className="w-5 h-5 text-red-500 flex-shrink-0" />
            <p className="text-red-700">Erreur: {error}</p>
          </div>
        ) : history.length === 0 ? (
          <div className="text-center py-16">
            <Clock className="w-20 h-20 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500 text-lg">Aucune analyse dans l'historique</p>
            <p className="text-gray-400 text-sm mt-2">Commencez par analyser un fichier audio</p>
          </div>
        ) : (
          <div className="space-y-4">
            {history.map((entry) => (
              <div
                key={entry.id}
                className="p-5 rounded-xl border border-gray-200 hover:border-purple-300 hover:shadow-md transition-all bg-white"
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-4 flex-1">
                    <div className="p-3 bg-gradient-to-br from-purple-100 to-indigo-100 rounded-xl">
                      <FileAudio className="w-6 h-6 text-purple-600" />
                    </div>
                    <div className="flex-1">
                      <h3 className="text-lg font-semibold text-gray-900 mb-2">
                        {entry.filename || 'Audio sans nom'}
                      </h3>
                      <div className="grid grid-cols-3 gap-4 mb-3">
                        <div className="flex items-center space-x-2 text-sm text-gray-500">
                          <Clock className="w-4 h-4" />
                          <span>Durée: <strong className="text-gray-700">{entry.duration_seconds.toFixed(2)}s</strong></span>
                        </div>
                        <div className="flex items-center space-x-2 text-sm text-gray-500">
                          <Activity className="w-4 h-4" />
                          <span>Fenêtres: <strong className="text-gray-700">{entry.num_windows}</strong></span>
                        </div>
                        <div className="flex items-center space-x-2 text-sm text-gray-500">
                          <AlertTriangle className="w-4 h-4" />
                          <span>Alertes: <strong className={entry.alerts_count > 0 ? 'text-red-600' : 'text-gray-700'}>{entry.alerts_count}</strong></span>
                        </div>
                      </div>
                      {entry.detected_events.length > 0 && (
                        <div className="flex flex-wrap gap-2">
                          {entry.detected_events.map((event, idx) => (
                            <span
                              key={idx}
                              className="px-3 py-1 bg-gradient-to-r from-purple-100 to-indigo-100 text-purple-700 rounded-full text-xs font-medium"
                            >
                              {event}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                  <div className="text-right ml-4 flex flex-col items-end space-y-2">
                    <div className="flex items-center space-x-1 text-sm text-gray-500">
                      <Calendar className="w-4 h-4" />
                      <span>{new Date(entry.created_at).toLocaleString('fr-FR')}</span>
                    </div>
                    <p className="text-xs text-gray-400 font-mono">
                      Session: {entry.session_id.slice(0, 8)}...
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default History;
