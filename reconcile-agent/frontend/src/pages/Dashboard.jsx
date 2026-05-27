import { useEffect, useState } from 'react'
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts'
import { TrendingUp, AlertTriangle, CheckCircle, Clock, RefreshCw, Play } from 'lucide-react'
import axios from 'axios'

const COLORS = { MATCHED: '#0F766E', PARTIAL: '#D97706', EXCEPTION: '#DC2626', UNMATCHED: '#9D9590' }

export default function Dashboard({ onNavigate }) {
  const [stats, setStats] = useState(null)
  const [jobs, setJobs] = useState([])
  const [seeding, setSeeding] = useState(false)
  const [loading, setLoading] = useState(true)

  const load = async () => {
    try {
      const [s, j] = await Promise.all([
        axios.get('/api/transactions/stats'),
        axios.get('/api/reconciliation/jobs')
      ])
      setStats(s.data)
      setJobs(j.data.jobs || [])
    } catch {}
    setLoading(false)
  }

  useEffect(() => { load() }, [])

  const seed = async () => {
    setSeeding(true)
    try { await axios.post('/api/transactions/seed?count=20') } catch {}
    await load()
    setSeeding(false)
  }

  const pieData = stats ? [
    { name: 'Matched', value: stats.matched },
    { name: 'Partial', value: stats.partial },
    { name: 'Exception', value: stats.exceptions },
    { name: 'Unmatched', value: stats.unmatched },
  ].filter(d => d.value > 0) : []

  const barData = jobs.slice(0, 6).reverse().map(j => ({
    name: j.job_id?.slice(-6),
    Matched: j.matched,
    Partial: j.partial,
    Exceptions: j.exceptions,
  }))

  const matchRate = stats && stats.total > 0
    ? Math.round((stats.matched / stats.total) * 100)
    : 0

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
        <div>
          <div className="page-title">Reconciliation Dashboard</div>
          <div className="page-sub">AI-powered transaction matching · RhythmFlows Domain</div>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          <button className="btn btn-secondary" onClick={load} disabled={loading}>
            <RefreshCw size={14} /> Refresh
          </button>
          <button className="btn btn-secondary" onClick={seed} disabled={seeding}>
            {seeding ? 'Seeding...' : '+ Seed 20 Transactions'}
          </button>
          <button className="btn btn-primary" onClick={() => onNavigate('agent')}>
            <Play size={14} /> Run AI Agent
          </button>
        </div>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>Loading...</div>
      ) : (
        <>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-label">Total Transactions</div>
              <div className="stat-value">{stats?.total ?? 0}</div>
              <div className="stat-accent" style={{ color: 'var(--text-muted)' }}>
                <Clock size={12} /> All sources
              </div>
            </div>
            <div className="stat-card" style={{ borderTop: '3px solid var(--teal)' }}>
              <div className="stat-label">Matched</div>
              <div className="stat-value" style={{ color: 'var(--teal)' }}>{stats?.matched ?? 0}</div>
              <div className="stat-accent" style={{ color: 'var(--teal)' }}>
                <CheckCircle size={12} /> Match rate: {matchRate}%
              </div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: matchRate + '%', background: 'var(--teal)' }} />
              </div>
            </div>
            <div className="stat-card" style={{ borderTop: '3px solid var(--amber)' }}>
              <div className="stat-label">Unmatched / Partial</div>
              <div className="stat-value" style={{ color: 'var(--amber)' }}>
                {(stats?.unmatched ?? 0) + (stats?.partial ?? 0)}
              </div>
              <div className="stat-accent" style={{ color: 'var(--amber)' }}>
                <TrendingUp size={12} /> Needs review
              </div>
            </div>
            <div className="stat-card" style={{ borderTop: '3px solid var(--coral)' }}>
              <div className="stat-label">Exceptions</div>
              <div className="stat-value" style={{ color: 'var(--coral)' }}>{stats?.exceptions ?? 0}</div>
              <div className="stat-accent" style={{ color: 'var(--coral)' }}>
                <AlertTriangle size={12} /> High priority
              </div>
            </div>
          </div>

          <div className="chart-grid">
            <div className="card">
              <div className="card-header">
                <div className="card-title">Match Distribution</div>
              </div>
              {pieData.length > 0 ? (
                <ResponsiveContainer width="100%" height={220}>
                  <PieChart>
                    <Pie data={pieData} cx="50%" cy="50%" innerRadius={55} outerRadius={90}
                      dataKey="value" paddingAngle={3}>
                      {pieData.map((entry, i) => (
                        <Cell key={i} fill={COLORS[entry.name.toUpperCase()] || '#9D9590'} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(v, n) => [v, n]} />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <div style={{ height: 220, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', fontSize: 13 }}>
                  Seed transactions and run agent to see data
                </div>
              )}
              <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', marginTop: 8 }}>
                {Object.entries(COLORS).map(([k, v]) => (
                  <div key={k} style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, color: 'var(--text-muted)' }}>
                    <div style={{ width: 10, height: 10, borderRadius: 2, background: v }} />
                    {k}
                  </div>
                ))}
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div className="card-title">Agent Runs History</div>
              </div>
              {barData.length > 0 ? (
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={barData} barSize={16}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD5" />
                    <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#9D9590' }} />
                    <YAxis tick={{ fontSize: 11, fill: '#9D9590' }} />
                    <Tooltip />
                    <Bar dataKey="Matched" fill="#0F766E" radius={[4,4,0,0]} />
                    <Bar dataKey="Partial" fill="#D97706" radius={[4,4,0,0]} />
                    <Bar dataKey="Exceptions" fill="#DC2626" radius={[4,4,0,0]} />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div style={{ height: 220, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', fontSize: 13 }}>
                  No agent runs yet
                </div>
              )}
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <div className="card-title">Recent Reconciliation Jobs</div>
            </div>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Job ID</th>
                    <th>Status</th>
                    <th>Total</th>
                    <th>Matched</th>
                    <th>Partial</th>
                    <th>Exceptions</th>
                    <th>Completed</th>
                  </tr>
                </thead>
                <tbody>
                  {jobs.length === 0 ? (
                    <tr><td colSpan={7} style={{ textAlign: 'center', color: 'var(--text-muted)', padding: 28 }}>No jobs yet. Run the AI Agent to start.</td></tr>
                  ) : (
                    jobs.slice(0, 8).map(j => (
                      <tr key={j.job_id}>
                        <td className="mono">{j.job_id}</td>
                        <td>
                          <span className={`badge badge-${j.status === 'DONE' ? 'matched' : 'unmatched'}`}>
                            {j.status}
                          </span>
                        </td>
                        <td>{j.total_transactions}</td>
                        <td style={{ color: 'var(--teal)', fontWeight: 500 }}>{j.matched}</td>
                        <td style={{ color: 'var(--amber)', fontWeight: 500 }}>{j.partial}</td>
                        <td style={{ color: 'var(--coral)', fontWeight: 500 }}>{j.exceptions}</td>
                        <td style={{ color: 'var(--text-muted)', fontSize: 12 }}>
                          {j.completed_at ? new Date(j.completed_at).toLocaleString() : '—'}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
