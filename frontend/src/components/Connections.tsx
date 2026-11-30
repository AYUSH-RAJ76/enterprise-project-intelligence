import { useEffect, useState } from 'react';
import { api, type IntegrationStatus } from '../services/api';

export function Connections({ onBack }: { onBack: () => void }) {
  const [items, setItems] = useState<IntegrationStatus[]>([]);
  const [error, setError] = useState('');
  const refresh = () => api.integrationStatus().then(setItems).catch(e => setError(e.message));

  useEffect(() => {
    refresh();
  }, []);

  const connect = async (name: string) => {
    if (name === 'gmail') {
      const result = await api.gmailAuth();
      window.location.href = result.authorization_url;
      return;
    }
    try {
      await api.integrationHealth(name);
      refresh();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Connection failed');
    }
  };

  return <div className="connections">
    <div className="connection-head"><button onClick={onBack}>Back</button><div><div className="eyebrow">WORKSPACE</div><h1>Connections</h1></div></div>
    <p className="muted">Read-only access to project intelligence sources. Credentials are never displayed.</p>
    {error && <div className="error">{error}</div>}
    {items.map(item => <div className="connection-card" key={item.integration}>
      <div><h2>{item.display_name}</h2><p>{item.connected ? 'Configured' : 'Not connected'} - Read-only</p>{item.last_success && <small>Last verified {new Date(item.last_success).toLocaleString()}</small>}{item.error && <small className="bad">{item.error}</small>}</div>
      <div><span className={`status ${item.connected ? 'ok' : ''}`}>{item.connected ? 'Connected' : 'Disconnected'}</span><button onClick={() => item.connected ? api.disconnectIntegration(item.integration).then(refresh) : connect(item.integration)}>{item.connected ? 'Disconnect' : 'Connect'}</button></div>
    </div>)}
  </div>;
}
