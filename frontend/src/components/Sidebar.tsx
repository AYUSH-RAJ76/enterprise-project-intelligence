import type { Conversation } from '../types';
export function Sidebar({ conversations, active, onSelect, onNew, onDelete }: { conversations: Conversation[]; active?: string; onSelect: (id: string) => void; onNew: () => void; onDelete: (id: string) => void }) {
  return <aside className="sidebar"><div className="brand"><span className="logo">✦</span><span>Project Intelligence</span></div><button className="new-chat" onClick={onNew}>＋ New conversation</button><div className="history">{conversations.map(c => <div key={c.id} className={`history-row ${active === c.id ? 'active' : ''}`}><button onClick={() => onSelect(c.id)}>{c.title}</button><button className="delete" onClick={() => onDelete(c.id)}>×</button></div>)}</div><div className="sidebar-footer">Enterprise AI workspace</div></aside>;
}

