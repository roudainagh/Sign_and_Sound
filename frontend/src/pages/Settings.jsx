import { usePreferences } from '../hooks/useApi';
import { getEvents } from '../services/api';
import { useState, useEffect } from 'react';
import { 
  Bell, 
  Settings as SettingsIcon, 
  Check, 
  X,
  Volume2,
  Shield
} from 'lucide-react';

const Settings = () => {
  const { preferences, loading, error, update } = usePreferences();
  const [events, setEvents] = useState([]);
  const [localPrefs, setLocalPrefs] = useState({
    enabled: true,
    minimum_priority: 'LOW',
    muted_events: [],
  });
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState(null);

  useEffect(() => {
    getEvents().then(data => setEvents(data.events));
  }, []);

  useEffect(() => {
    if (preferences) {
      setLocalPrefs({
        enabled: preferences.enabled,
        minimum_priority: preferences.minimum_priority,
        muted_events: preferences.muted_events,
      });
    }
  }, [preferences]);

  const handleToggleMuted = (eventName) => {
    setLocalPrefs(prev => ({
      ...prev,
      muted_events: prev.muted_events.includes(eventName)
        ? prev.muted_events.filter(e => e !== eventName)
        : [...prev.muted_events, eventName],
    }));
  };

  const handleSave = async () => {
    setSaving(true);
    setSaveMessage(null);

    try {
      await update(localPrefs);
      setSaveMessage({ type: 'success', text: 'Préférences enregistrées avec succès' });
      setTimeout(() => setSaveMessage(null), 3000);
    } catch (err) {
      setSaveMessage({ type: 'error', text: 'Erreur lors de l\'enregistrement' });
      setTimeout(() => setSaveMessage(null), 3000);
    } finally {
      setSaving(false);
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'HIGH': return { bg: 'bg-red-100', text: 'text-red-800', border: 'border-red-200' };
      case 'MEDIUM': return { bg: 'bg-yellow-100', text: 'text-yellow-800', border: 'border-yellow-200' };
      case 'LOW': return { bg: 'bg-green-100', text: 'text-green-800', border: 'border-green-200' };
      default: return { bg: 'bg-gray-100', text: 'text-gray-800', border: 'border-gray-200' };
    }
  };

  if (loading) {
    return (
      <div>
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Paramètres</h1>
          <p className="text-gray-600">Configurez vos préférences de notification</p>
        </div>
        <div className="animate-pulse space-y-4">
          {[1, 2, 3].map(i => (
            <div key={i} className="h-24 bg-gray-200 rounded-xl"></div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Paramètres</h1>
        <p className="text-gray-600">Configurez vos préférences de notification</p>
      </div>

      <div className="space-y-6">
        {/* Notifications Toggle */}
        <div className="card p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-6 flex items-center space-x-2">
            <Bell className="w-5 h-5 text-purple-500" />
            <span>Notifications</span>
          </h2>

          <div className="flex items-center justify-between py-4 border-b border-gray-100">
            <div>
              <p className="font-medium text-gray-900">Activer les notifications</p>
              <p className="text-sm text-gray-500">Recevoir des alertes pour les événements détectés</p>
            </div>
            <label className="toggle">
              <input
                type="checkbox"
                checked={localPrefs.enabled}
                onChange={(e) => setLocalPrefs(prev => ({ ...prev, enabled: e.target.checked }))}
              />
              <span className="toggle-slider"></span>
            </label>
          </div>

          <div className="py-4">
            <label className="block font-medium text-gray-900 mb-3">
              Priorité minimale
            </label>
            <div className="grid grid-cols-3 gap-3">
              {['LOW', 'MEDIUM', 'HIGH'].map((priority) => (
                <button
                  key={priority}
                  onClick={() => setLocalPrefs(prev => ({ ...prev, minimum_priority: priority }))}
                  className={`p-4 rounded-xl border-2 transition-all ${
                    localPrefs.minimum_priority === priority
                      ? getPriorityColor(priority).border + ' ' + getPriorityColor(priority).bg
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <span className={`font-semibold ${localPrefs.minimum_priority === priority ? getPriorityColor(priority).text : 'text-gray-700'}`}>
                    {priority}
                  </span>
                </button>
              ))}
            </div>
            <p className="text-sm text-gray-500 mt-3">
              Seuil minimum de priorité pour générer une alerte
            </p>
          </div>
        </div>

        {/* Monitored Events */}
        <div className="card p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-6 flex items-center space-x-2">
            <Shield className="w-5 h-5 text-blue-500" />
            <span>Événements surveillés</span>
          </h2>

          <div className="space-y-3">
            {events.map((event) => {
              const colors = getPriorityColor(event.priority);
              const isMuted = localPrefs.muted_events.includes(event.name);
              return (
                <div
                  key={event.name}
                  className={`flex items-center justify-between p-4 rounded-xl border-2 transition-all ${
                    isMuted ? 'bg-gray-50 border-gray-200 opacity-60' : colors.bg + ' ' + colors.border
                  }`}
                >
                  <div className="flex items-center space-x-4">
                    <div className={`p-2 rounded-lg ${isMuted ? 'bg-gray-200' : colors.icon}`}>
                      <Volume2 className="w-5 h-5 text-white" />
                    </div>
                    <div>
                      <p className="font-medium text-gray-900">{event.display_name}</p>
                      <div className="flex items-center space-x-2 text-sm text-gray-500 mt-1">
                        <span className={`px-2 py-0.5 rounded text-xs font-medium ${colors.text}`}>
                          {event.priority}
                        </span>
                        <span>Seuil: {(event.threshold * 100).toFixed(0)}%</span>
                      </div>
                    </div>
                  </div>
                  <label className="toggle">
                    <input
                      type="checkbox"
                      checked={!isMuted}
                      onChange={() => handleToggleMuted(event.name)}
                    />
                    <span className="toggle-slider"></span>
                  </label>
                </div>
              );
            })}
          </div>
        </div>

        {/* Save Button */}
        <div className="flex items-center justify-between">
          {saveMessage && (
            <div className={`flex items-center space-x-2 px-4 py-3 rounded-xl ${
              saveMessage.type === 'success' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
            }`}>
              {saveMessage.type === 'success' ? (
                <Check className="w-5 h-5" />
              ) : (
                <X className="w-5 h-5" />
              )}
              <span>{saveMessage.text}</span>
            </div>
          )}
          <button
            onClick={handleSave}
            disabled={saving}
            className={`ml-auto px-8 py-4 rounded-xl font-semibold text-white transition-all flex items-center space-x-2 ${
              saving
                ? 'bg-gray-300 cursor-not-allowed'
                : 'bg-gradient-to-r from-purple-600 to-indigo-600 hover:shadow-lg hover:scale-[1.02]'
            }`}
          >
            {saving ? (
              <>
                <div className="spinner"></div>
                <span>Enregistrement...</span>
              </>
            ) : (
              <>
                <SettingsIcon className="w-5 h-5" />
                <span>Enregistrer les préférences</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};

export default Settings;
