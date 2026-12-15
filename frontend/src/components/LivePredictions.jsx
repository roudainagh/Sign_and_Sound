import { Activity } from 'lucide-react';

const LivePredictions = ({ predictions }) => {
  return (
    <div className="space-y-2">
      <h3 className="text-lg font-semibold text-gray-900 flex items-center space-x-2">
        <Activity className="w-5 h-5 text-blue-500" />
        <span>Dernières détections</span>
      </h3>
      
      {predictions.length === 0 ? (
        <p className="text-sm text-gray-500 text-center py-4">
          Aucune détection pour le moment
        </p>
      ) : (
        <div className="space-y-2 max-h-48 overflow-y-auto">
          {predictions.map((pred, index) => (
            <div
              key={index}
              className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
            >
              <div>
                <p className="font-medium text-gray-900">{pred.predicted_label || pred.predicted_class}</p>
                <p className="text-xs text-gray-500">
                  {pred.start_sec?.toFixed(1)}s - {pred.end_sec?.toFixed(1)}s
                </p>
              </div>
              <div className="text-right">
                <p className="font-semibold text-blue-600">
                  {(pred.confidence * 100).toFixed(1)}%
                </p>
                <p className="text-xs text-gray-500">{pred.decision}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default LivePredictions;
