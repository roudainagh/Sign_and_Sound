import { useHealth, useModelInfo, useAlerts } from '../hooks/useApi';
import { Link } from 'react-router-dom';
import { 
  CheckCircle, 
  XCircle, 
  AlertTriangle, 
  Activity,
  TrendingUp,
  Clock,
  Cpu,
  Server
} from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';

const Dashboard = () => {
  const { health, loading: healthLoading, error: healthError } = useHealth();
  const { modelInfo, loading: modelLoading } = useModelInfo();
  const { alerts, loading: alertsLoading } = useAlerts();

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'HIGH': return { bg: 'bg-red-100', text: 'text-red-800', hex: '#ef4444' };
      case 'MEDIUM': return { bg: 'bg-yellow-100', text: 'text-yellow-800', hex: '#f59e0b' };
      case 'LOW': return { bg: 'bg-green-100', text: 'text-green-800', hex: '#10b981' };
      default: return { bg: 'bg-gray-100', text: 'text-gray-800', hex: '#6b7280' };
    }
  };

  // Prepare data for pie chart
  const alertDistribution = alerts.reduce((acc, alert) => {
    acc[alert.priority] = (acc[alert.priority] || 0) + 1;
    return acc;
  }, {});

  const pieData = Object.entries(alertDistribution).map(([name, value]) => ({
    name,
    value,
    color: getPriorityColor(name).hex
  }));

  const COLORS = {
    HIGH: '#ef4444',
    MEDIUM: '#f59e0b',
    LOW: '#10b981'
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Dashboard</h1>
        <p className="text-gray-600">Vue d'ensemble du système HearAI Sound</p>
      </div>

      {/* Status Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-medium text-gray-500">État Backend</h3>
            <Server className="w-5 h-5 text-gray-400" />
          </div>
          {healthLoading ? (
            <div className="animate-pulse h-8 bg-gray-200 rounded"></div>
          ) : healthError ? (
            <div className="flex items-center space-x-2">
              <XCircle className="w-6 h-6 text-red-500" />
              <span className="text-lg font-bold text-red-600">Erreur</span>
            </div>
          ) : (
            <div className="flex items-center space-x-2">
              <CheckCircle className="w-6 h-6 text-green-500" />
              <span className="text-2xl font-bold text-green-600">OK</span>
            </div>
          )}
        </div>

        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-medium text-gray-500">État Modèle IA</h3>
            <Cpu className="w-5 h-5 text-gray-400" />
          </div>
          {modelLoading ? (
            <div className="animate-pulse h-8 bg-gray-200 rounded"></div>
          ) : (
            <div className="flex items-center space-x-2">
              {health?.model_loaded ? (
                <>
                  <CheckCircle className="w-6 h-6 text-green-500" />
                  <span className="text-2xl font-bold text-green-600">Chargé</span>
                </>
              ) : (
                <>
                  <XCircle className="w-6 h-6 text-red-500" />
                  <span className="text-2xl font-bold text-red-600">Non chargé</span>
                </>
              )}
            </div>
          )}
        </div>

        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-medium text-gray-500">Alertes</h3>
            <AlertTriangle className="w-5 h-5 text-gray-400" />
          </div>
          {alertsLoading ? (
            <div className="animate-pulse h-8 bg-gray-200 rounded"></div>
          ) : (
            <div className="flex items-center space-x-2">
              <Activity className="w-6 h-6 text-blue-500" />
              <span className="text-2xl font-bold text-blue-600">{alerts.length}</span>
            </div>
          )}
        </div>

        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-medium text-gray-500">Périphérique</h3>
            <TrendingUp className="w-5 h-5 text-gray-400" />
          </div>
          {modelLoading ? (
            <div className="animate-pulse h-8 bg-gray-200 rounded"></div>
          ) : (
            <div className="flex items-center space-x-2">
              <Clock className="w-6 h-6 text-purple-500" />
              <span className="text-lg font-bold text-gray-700">
                {modelInfo?.device || 'N/A'}
              </span>
            </div>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Model Info */}
        {modelInfo && (
          <div className="card p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center space-x-2">
              <Cpu className="w-5 h-5 text-purple-500" />
              <span>Informations Modèle</span>
            </h2>
            <div className="space-y-4">
              <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <span className="text-sm text-gray-500">Type</span>
                <span className="font-medium text-gray-900">{modelInfo.model_type}</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <span className="text-sm text-gray-500">Classes</span>
                <span className="font-medium text-gray-900">{modelInfo.num_classes}</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <span className="text-sm text-gray-500">Sample Rate</span>
                <span className="font-medium text-gray-900">{modelInfo.sample_rate} Hz</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <span className="text-sm text-gray-500">Window Duration</span>
                <span className="font-medium text-gray-900">{modelInfo.window_duration}s</span>
              </div>
            </div>
          </div>
        )}

        {/* Alert Distribution Chart */}
        {pieData.length > 0 && (
          <div className="card p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center space-x-2">
              <Activity className="w-5 h-5 text-blue-500" />
              <span>Répartition des Alertes</span>
            </h2>
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {/* Recent Alerts */}
      <div className="card p-6">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-xl font-semibold text-gray-900 flex items-center space-x-2">
            <AlertTriangle className="w-5 h-5 text-orange-500" />
            <span>Alertes Récentes</span>
          </h2>
          <Link to="/alerts" className="text-purple-600 hover:text-purple-800 text-sm font-medium flex items-center space-x-1">
            <span>Voir toutes</span>
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
          </Link>
        </div>
        {alertsLoading ? (
          <div className="animate-pulse space-y-4">
            {[1, 2, 3].map(i => (
              <div key={i} className="h-16 bg-gray-200 rounded-lg"></div>
            ))}
          </div>
        ) : alerts.length === 0 ? (
          <div className="text-center py-12">
            <CheckCircle className="w-16 h-16 text-green-400 mx-auto mb-4" />
            <p className="text-gray-500">Aucune alerte récente</p>
          </div>
        ) : (
          <div className="space-y-3">
            {alerts.slice(0, 5).map((alert) => {
              const colors = getPriorityColor(alert.priority);
              return (
                <div
                  key={alert.id}
                  className={`flex items-center justify-between p-4 rounded-lg border transition-all hover:shadow-md ${
                    alert.is_read ? 'bg-gray-50 border-gray-200' : 'bg-white border-purple-200'
                  }`}
                >
                  <div className="flex items-center space-x-4">
                    <span className={`px-3 py-1 rounded-full text-xs font-bold ${colors.bg} ${colors.text}`}>
                      {alert.priority}
                    </span>
                    <div>
                      <p className="font-medium text-gray-900">{alert.title}</p>
                      <p className="text-sm text-gray-500">{alert.event}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-sm text-gray-500">
                      {new Date(alert.timestamp_utc).toLocaleString('fr-FR')}
                    </p>
                    <p className="text-xs text-gray-400">
                      Confiance: {(alert.confidence * 100).toFixed(1)}%
                    </p>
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

export default Dashboard;
