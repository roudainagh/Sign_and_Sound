import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import AudioUpload from './pages/AudioUpload';
import LiveListening from './pages/LiveListening';
import Alerts from './pages/Alerts';
import History from './pages/History';

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Navigate to="/live" replace />} />
          <Route path="/upload" element={<AudioUpload />} />
          <Route path="/live" element={<LiveListening />} />
          <Route path="/alerts" element={<Alerts />} />
          <Route path="/history" element={<History />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;
