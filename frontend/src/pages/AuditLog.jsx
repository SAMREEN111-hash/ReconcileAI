import { useEffect, useState } from 'react'
import { RefreshCw, Shield } from 'lucide-react'
import axios from 'axios'

export default function AuditLog() {
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const res = await axios.get('/api/reconciliation/audit')
      setLogs(res.data.logs || [])
    } catch {}
    setLoading(false)
  }

  useEffect(() => { load() }, [])

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
        <div>
          <div className="page-title">Audit Log</div>
          <div className="page-sub">Immutable record of all agent actions and reconciliation events</div>
        </div>
        <button className="btn btn-secondary" onClick={load}>
          <RefreshCw size={14} /> Refresh
        </button>
      </div>

      <div className="card" style={{ padding: 0 }}>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Job ID</th>
                <th>Action</th>
                <th>Detail</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr><td colSpan={4} style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>Loading...</td></tr>
              ) : logs.length === 0 ? (
                <tr>
                  <td colSpan={4} style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>
                    <Shield size={24} style={{ margin: '0 auto 10px', display: 'block', opacity: 0.3 }} />
                    No audit events yet. Run the AI Agent to generate entries.
                  </td>
                </tr>
              ) : (
                logs.map(l => (
                  <tr key={l.id}>
                    <td style={{ fontSize: 12, color: 'var(--text-muted)', fontFamily: 'DM Mono, monospace' }}>
                      {new Date(l.timestamp).toLocaleString('en-IN')}
                    </td>
                    <td className="mono" style={{ fontSize: 12 }}>{l.job_id}</td>
                    <td>
                      <span style={{
                        display: 'inline-block',
                        background: 'var(--teal-light)', color: 'var(--teal-dark)',
                        padding: '2px 10px', borderRadius: 20, fontSize: 11, fontWeight: 600
                      }}>
                        {l.action}
                      </span>
                    </td>
                    <td style={{ fontSize: 13, color: 'var(--text-muted)' }}>{l.detail}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
