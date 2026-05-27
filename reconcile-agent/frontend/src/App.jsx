import { useState } from 'react'
import { LayoutDashboard, GitMerge, List, FileText, Bot } from 'lucide-react'
import Dashboard from './pages/Dashboard'
import Transactions from './pages/Transactions'
import AgentRun from './pages/AgentRun'
import AuditLog from './pages/AuditLog'

const NAV = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'agent', label: 'AI Agent', icon: Bot },
  { id: 'transactions', label: 'Transactions', icon: List },
  { id: 'audit', label: 'Audit Log', icon: FileText },
]

export default function App() {
  const [page, setPage] = useState('dashboard')

  const pages = {
    dashboard: <Dashboard onNavigate={setPage} />,
    agent: <AgentRun />,
    transactions: <Transactions />,
    audit: <AuditLog />,
  }

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-logo">
          <div className="logo-mark">ReconcileAI</div>
          <div className="logo-sub">v1.0 · AI-Powered</div>
        </div>
        <nav className="sidebar-nav">
          {NAV.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`nav-item ${page === id ? 'active' : ''}`}
              onClick={() => setPage(id)}
            >
              <Icon />
              {label}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="agent-badge">
            <div className="agent-dot" />
            Agent Online
          </div>
        </div>
      </aside>
      <main className="main">
        {pages[page]}
      </main>
    </div>
  )
}
