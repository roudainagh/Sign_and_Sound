import { useAlerts } from '../hooks/useApi';
import { useState } from 'react';
import { 
  Bell, 
  Filter, 
  CheckCircle2, 
  AlertTriangle,
  Clock,
  X
} from 'lucide-react';

const Alerts = () => {
  const { alerts, loading, error, markAsRead } = useAlerts();
  const [filter, setFilter] = useState('all'); // all, unread, high, medium, low

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'HIGH': return { bg: 'bg-red-100', text: 'text-red-800', border: 'border-red-200', icon: 'bg-red-500' };
      case 'MEDIUM': return { bg: 'bg-yellow-100', text: 'text-yellow-800', border: 'border-yellow-200', icon: 'bg-yellow-500' };
      case 'LOW': return { bg: 'bg-green-100', text: 'text-green-800', border: 'border-green-200', icon: 'bg-green-500' };
      default: return { bg: 'bg-gray-100', text: 'text-gray-800', border: 'border-gray-200', icon: 'bg-gray-500' };
    }
  };

  const filteredAlerts = alerts.filter(alert => {
    if (filter === 'all') return true;
    if (filter === 'unread') return !alert.is_read;
    return alert.priority === filter;
  });

  const handleMarkAsRead = async (alertId) => {
    await markAsRead(alertId);
  };

  const handleMarkAllAsRead = async () => {
    for (const alert of alerts.filter(a => !a.is_read)) {
      await markAsRead(alert.id);
    }
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Alertes</h1>
        <p className="text-gray-600">Consultez et gérez toutes les alertes générées</p>
      </div>

      {/* Filters */}
      <div className="card p-4 mb-6">
        <div className="flex flex-wrap items-center gap-2">
          <Filter className="w-5 h-5 text-gray-400" />
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              filter === 'all'
                ? 'bg-gradient-to-r from-purple-600 to-indigo-600 text-white'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            Toutes ({alerts.length})
          </button>
          <button
            onClick={() => setFilter('unread')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              filter === 'unread'
                ? 'bg-gradient-to-r from-purple-600 to-indigo-600 text-white'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            Non lues ({alerts.filter(a => !a.is_read).length})
          </button>
          <div className="w-px h-6 bg-gray-300 mx-2"></div>
          <button
            onClick={() => setFilter('HIGH')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              filter === 'HIGH'
                ? 'bg-red-500 text-white'
                : 'bg-red-100 text-red-700 hover:bg-red-200'
            }`}
          >
            HIGH
          </button>
          <button
            onClick={() => setFilter('MEDIUM')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              filter === 'MEDIUM'
                ? 'bg-yellow-500 text-white'
                : 'bg-yellow-100 text-yellow-700 hover:bg-yellow-200'
            }`}
          >
            MEDIUM
          </button>
          <button
            onClick={() => setFilter('LOW')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              filter === 'LOW'
                ? 'bg-green-500 text-white'
                : 'bg-green-100 text-green-700 hover:bg-green-200'
            }`}
          >
            LOW
          </button>
          {alerts.filter(a => !a.is_read).length > 0 && (
            <button
              onClick={handleMarkAllAsRead}
              className="ml-auto px-4 py-2 rounded-lg text-sm font-medium bg-gray-100 text-gray-600 hover:bg-gray-200 transition-all"
            >
              Tout marquer comme lu
            </button>
          )}
        </div>
      </div>

      <div className="card p-6">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-xl font-semibold text-gray-900 flex items-center space-x-2">
            <Bell className="w-5 h-5 text-orange-500" />
            <span>Liste des alertes ({filteredAlerts.length})</span>
          </h2>
        </div>

        {loading ? (
          <div className="animate-pulse space-y-4">
            {[1, 2, 3, 4, 5].map(i => (
              <div key={i} className="h-24 bg-gray-200 rounded-xl"></div>
            ))}
          </div>
        ) : error ? (
          <div className="p-6 bg-red-50 border border-red-200 rounded-xl flex items-center space-x-3">
            <X className="w-5 h-5 text-red-500 flex-shrink-0" />
            <p className="text-red-700">Erreur: {error}</p>
          </div>
        ) : filteredAlerts.length === 0 ? (
          <div className="text-center py-16">
            <CheckCircle2 className="w-20 h-20 text-green-400 mx-auto mb-4" />
            <p className="text-gray-500 text-lg">Aucune alerte à afficher</p>
            <p className="text-gray-400 text-sm mt-2">
              {filter !== 'all' ? 'Essayez de changer le filtre' : 'Le système n\'a généré aucune alerte'}
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {filteredAlerts.map((alert) => {
              const colors = getPriorityColor(alert.priority);
              return (
                <div
                  key={alert.id}
                  className={`p-5 rounded-xl border-2 transition-all hover:shadow-md ${
                    alert.is_read
                      ? 'bg-gray-50 border-gray-200 opacity-75'
                      : `${colors.bg} ${colors.border}`
                  }`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex items-start space-x-4 flex-1">
                      <div className={`p-2 rounded-lg ${colors.icon}`}>
                        <AlertTriangle className="w-5 h-5 text-white" />
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center space-x-3 mb-2 flex-wrap">
                          <span className={`px-3 py-1 rounded-full text-xs font-bold uppercase ${colors.text}`}>
                            {alert.priority}
                          </span>
                          {!alert.is_read && (
                            <span className="px-3 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800 flex items-center space-x-1">
                              <div className="w-2 h-2 bg-blue-500 rounded-full pulse"></div>
                              <span>Nouveau</span>
                            </span>
                          )}
                        </div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-1">
                          {alert.title}
                        </h3>
                        <p className="text-gray-600 mb-3">{alert.message}</p>
                        <div className="flex items-center space-x-4 text-sm text-gray-500">
                          <span className="flex items-center space-x-1">
                            <span className="font-medium">Événement:</span>
                            <span className="font-semibold text-gray-700">{alert.event_label || alert.event}</span>
                          </span>
                          <span className="flex items-center space-x-1">
                            <span className="font-medium">Confiance:</span>
                            <span className="font-semibold text-gray-700">{(alert.confidence * 100).toFixed(1)}%</span>
                          </span>
                        </div>
                      </div>
                    </div>
                    <div className="text-right ml-4 flex flex-col items-end space-y-2">
                      <div className="flex items-center space-x-1 text-sm text-gray-500">
                        <Clock className="w-4 h-4" />
                        <span>{new Date(alert.timestamp_utc).toLocaleString('fr-FR')}</span>
                      </div>
                      {!alert.is_read && (
                        <button
                          onClick={() => handleMarkAsRead(alert.id)}
                          className="text-sm text-purple-600 hover:text-purple-800 font-medium flex items-center space-x-1"
                        >
                          <CheckCircle2 className="w-4 h-4" />
                          <span>Marquer comme lu</span>
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default Alerts;
