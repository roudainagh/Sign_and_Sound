import { Bell, AlertCircle } from 'lucide-react';

const LiveAlerts = ({ alerts }) => {
  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'HIGH':
        return 'bg-red-50 border-red-200';
      case 'MEDIUM':
        return 'bg-yellow-50 border-yellow-200';
      case 'LOW':
        return 'bg-blue-50 border-blue-200';
      default:
        return 'bg-gray-50 border-gray-200';
    }
  };

  const getPriorityIconColor = (priority) => {
    switch (priority) {
      case 'HIGH':
        return 'text-red-500';
      case 'MEDIUM':
        return 'text-yellow-500';
      case 'LOW':
        return 'text-blue-500';
      default:
        return 'text-gray-500';
    }
  };

  return (
    <div className="space-y-2">
      <h3 className="text-lg font-semibold text-gray-900 flex items-center space-x-2">
        <Bell className="w-5 h-5 text-red-500" />
        <span>Alertes en direct</span>
      </h3>
      
      {alerts.length === 0 ? (
        <p className="text-sm text-gray-500 text-center py-4">
          Aucune alerte pour le moment
        </p>
      ) : (
        <div className="space-y-2 max-h-48 overflow-y-auto">
          {alerts.map((alert, index) => (
            <div
              key={index}
              className={`p-4 rounded-lg border ${getPriorityColor(alert.priority)}`}
            >
              <div className="flex items-start space-x-3">
                <AlertCircle className={`w-5 h-5 flex-shrink-0 mt-0.5 ${getPriorityIconColor(alert.priority)}`} />
                <div className="flex-1">
                  <p className="font-semibold text-gray-900">{alert.title}</p>
                  <p className="text-sm text-gray-600 mt-1">{alert.message}</p>
                  <div className="flex items-center space-x-2 mt-2">
                    <span className={`text-xs px-2 py-1 rounded-full ${getPriorityColor(alert.priority).replace('bg-', 'bg-opacity-20 text-').replace('border-', 'text-')}`}>
                      {alert.priority}
                    </span>
                    <span className="text-xs text-gray-500">
                      Confiance: {(alert.confidence * 100).toFixed(1)}%
                    </span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default LiveAlerts;
