import type { Conversation, Provider } from '../types';
export type IntegrationStatus = { integration: string; display_name: string; connected: boolean; authenticated: boolean; last_success?: string; error?: string; read_only: boolean };
const API = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000/api';
export const api = {
  conversations: () => fetch(`${API}/conversations`).then(r => r.json() as Promise<Conversation[]>),
  providers: () => fetch(`${API}/providers`).then(r => r.json() as Promise<Provider[]>),
  integrationStatus: () => fetch(`${API}/integrations/status`).then(r => r.json() as Promise<IntegrationStatus[]>),
  gmailAuth: () => fetch(`${API}/integrations/gmail/auth`).then(r => r.json() as Promise<{ authorization_url: string }>),
  integrationHealth: (name: string) => fetch(`${API}/integrations/${name}/health`).then(r => r.json()),
  disconnectIntegration: (name: string) => fetch(`${API}/integrations/${name}/disconnect`, { method: 'POST' }),
  conversation: (id: string) => fetch(`${API}/conversations/${id}`).then(r => r.json() as Promise<Conversation>),
  removeConversation: (id: string) => fetch(`${API}/conversations/${id}`, { method: 'DELETE' }),
  async streamChat(body: object, onEvent: (event: any) => void) {
    const response = await fetch(`${API}/chat`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    if (!response.ok || !response.body) throw new Error('Unable to connect to the chat service');
    const reader = response.body.getReader(); const decoder = new TextDecoder(); let buffer = '';
    while (true) { const { value, done } = await reader.read(); if (done) break; buffer += decoder.decode(value, { stream: true });
      const events = buffer.split('\n\n'); buffer = events.pop() ?? '';
      for (const raw of events) { const line = raw.split('\n').find(x => x.startsWith('data:')); if (line) onEvent(JSON.parse(line.slice(5))); }
    }
  }
};

