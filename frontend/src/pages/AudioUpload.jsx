import { useState } from 'react';
import { uploadAudio } from '../services/api';
import { 
  Upload, 
  FileAudio, 
  CheckCircle, 
  XCircle, 
  AlertCircle,
  Play,
  Clock,
  Activity
} from 'lucide-react';

const AudioUpload = () => {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileChange({ target: { files: e.dataTransfer.files } });
    }
  };

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setResult(null);
      setError(null);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    setError(null);

    try {
      const data = await uploadAudio(file);
      setResult(data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Erreur lors de l\'upload');
    } finally {
      setUploading(false);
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

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Analyse Audio</h1>
        <p className="text-gray-600">Uploadez un fichier audio pour détecter les événements sonores</p>
      </div>

      <div className="card p-6 mb-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center space-x-2">
          <Upload className="w-5 h-5 text-purple-500" />
          <span>Uploader un fichier audio</span>
        </h2>

        <div
          className={`border-2 border-dashed rounded-xl p-12 text-center transition-all duration-200 ${
            dragActive
              ? 'border-purple-500 bg-purple-50'
              : 'border-gray-300 hover:border-purple-400 hover:bg-gray-50'
          }`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          <input
            type="file"
            id="audio-upload"
            accept="audio/*"
            onChange={handleFileChange}
            className="hidden"
          />
          <label
            htmlFor="audio-upload"
            className="cursor-pointer inline-flex flex-col items-center"
          >
            <div className={`p-4 rounded-full mb-4 transition-all ${file ? 'bg-green-100' : 'bg-gray-100'}`}>
              {file ? (
                <CheckCircle className="w-12 h-12 text-green-500" />
              ) : (
                <Upload className="w-12 h-12 text-gray-400" />
              )}
            </div>
            <span className="text-lg font-medium text-gray-700 mb-2">
              {file ? file.name : 'Glissez-déposez ou cliquez pour sélectionner'}
            </span>
            {file && (
              <div className="flex items-center space-x-2 text-sm text-gray-500 mt-2">
                <FileAudio className="w-4 h-4" />
                <span>{(file.size / (1024 * 1024)).toFixed(2)} MB</span>
              </div>
            )}
            <p className="text-xs text-gray-400 mt-2">
              Formats supportés: WAV, MP3, OGG, FLAC
            </p>
          </label>
        </div>

        <button
          onClick={handleUpload}
          disabled={!file || uploading}
          className={`mt-6 w-full py-4 px-6 rounded-xl font-semibold text-white transition-all duration-200 flex items-center justify-center space-x-2 ${
            !file || uploading
              ? 'bg-gray-300 cursor-not-allowed'
              : 'bg-gradient-to-r from-purple-600 to-indigo-600 hover:shadow-lg hover:scale-[1.02]'
          }`}
        >
          {uploading ? (
            <>
              <div className="spinner"></div>
              <span>Analyse en cours...</span>
            </>
          ) : (
            <>
              <Play className="w-5 h-5" />
              <span>Lancer l'analyse</span>
            </>
          )}
        </button>

        {error && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-xl flex items-center space-x-3">
            <XCircle className="w-5 h-5 text-red-500 flex-shrink-0" />
            <p className="text-red-700">{error}</p>
          </div>
        )}
      </div>

      {result && (
        <div className="card p-6 fade-in">
          <h2 className="text-xl font-semibold text-gray-900 mb-6 flex items-center space-x-2">
            <Activity className="w-5 h-5 text-blue-500" />
            <span>Résultats de l'analyse</span>
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div className="bg-gradient-to-br from-purple-50 to-indigo-50 p-4 rounded-xl border border-purple-100">
              <div className="flex items-center space-x-2 mb-2">
                <FileAudio className="w-5 h-5 text-purple-500" />
                <span className="text-sm text-gray-500">Fichier</span>
              </div>
              <p className="font-semibold text-gray-900 truncate">{result.audio.filename}</p>
            </div>
            <div className="bg-gradient-to-br from-blue-50 to-cyan-50 p-4 rounded-xl border border-blue-100">
              <div className="flex items-center space-x-2 mb-2">
                <Clock className="w-5 h-5 text-blue-500" />
                <span className="text-sm text-gray-500">Durée</span>
              </div>
              <p className="font-semibold text-gray-900">{result.duration_seconds.toFixed(2)}s</p>
            </div>
            <div className="bg-gradient-to-br from-green-50 to-emerald-50 p-4 rounded-xl border border-green-100">
              <div className="flex items-center space-x-2 mb-2">
                <Activity className="w-5 h-5 text-green-500" />
                <span className="text-sm text-gray-500">Fenêtres</span>
              </div>
              <p className="font-semibold text-gray-900">{result.num_windows}</p>
            </div>
          </div>

          {result.alerts.length > 0 && (
            <div className="mb-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center space-x-2">
                <AlertCircle className="w-5 h-5 text-orange-500" />
                <span>Alertes détectées ({result.alerts.length})</span>
              </h3>
              <div className="space-y-3">
                {result.alerts.map((alert, index) => {
                  const colors = getPriorityColor(alert.priority);
                  return (
                    <div
                      key={index}
                      className={`p-4 rounded-xl border-2 ${colors.bg} ${colors.border}`}
                    >
                      <div className="flex justify-between items-start">
                        <div className="flex-1">
                          <div className="flex items-center space-x-2 mb-2">
                            <span className={`px-2 py-1 rounded text-xs font-bold uppercase ${colors.text}`}>
                              {alert.priority}
                            </span>
                            <span className="text-sm font-medium text-gray-600">
                              {alert.event}
                            </span>
                          </div>
                          <p className="font-bold text-gray-900">{alert.title}</p>
                          <p className="text-sm text-gray-600 mt-1">{alert.message}</p>
                        </div>
                        <div className="text-right ml-4">
                          <span className="text-lg font-bold text-gray-900">
                            {(alert.confidence * 100).toFixed(1)}%
                          </span>
                          <p className="text-xs text-gray-500">Confiance</p>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center space-x-2">
              <Activity className="w-5 h-5 text-blue-500" />
              <span>Prédictions par fenêtre</span>
            </h3>
            <div className="overflow-x-auto rounded-xl border border-gray-200">
              <table className="table">
                <thead>
                  <tr>
                    <th>Fenêtre</th>
                    <th>Temps</th>
                    <th>Classe</th>
                    <th>Confiance</th>
                  </tr>
                </thead>
                <tbody>
                  {result.windows.map((window) => (
                    <tr key={window.window_id}>
                      <td className="font-medium">{window.window_id}</td>
                      <td className="text-gray-500">
                        {window.start_sec.toFixed(1)}s - {window.end_sec.toFixed(1)}s
                      </td>
                      <td className="font-medium text-gray-900">{window.predicted_label || window.predicted_class}</td>
                      <td>
                        <div className="flex items-center space-x-2">
                          <div className="w-24 h-2 bg-gray-200 rounded-full overflow-hidden">
                            <div 
                              className="h-full bg-gradient-to-r from-purple-600 to-indigo-600 rounded-full"
                              style={{ width: `${window.confidence * 100}%` }}
                            ></div>
                          </div>
                          <span className="text-sm text-gray-500">
                            {(window.confidence * 100).toFixed(1)}%
                          </span>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AudioUpload;
