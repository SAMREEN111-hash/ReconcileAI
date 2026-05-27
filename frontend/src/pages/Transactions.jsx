import { useEffect, useState } from 'react'
import { Filter, RefreshCw } from 'lucide-react'
import axios from 'axios'

const fmt = (n) => n?.toLocaleString('en-IN', { maximumFractionDigits: 2 })

export default function Transactions() {
  const [txns, setTxns] = useState([])
  const [source, setSource] = useState('')
  const [status, setStatus] = useState('')
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const params = {}
      if (source) params.source = source
      if (status) params.status = status
      const res = await axios.get('/api/transactions/', { params })
      setTxns(res.data.transactions || [])
    } catch {}
    setLoading(false)
  }

  useEffect(() => { load() }, [source, status])

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
        <div>
          <div className="page-title">Transactions</div>
          <div className="page-sub">BANK and ERP ledger entries</div>
        </div>
        <button className="btn btn-secondary" onClick={load}>
          <RefreshCw size={14} /> Refresh
        </button>
      </div>

      <div style={{ display: 'flex', gap: 12, marginBottom: 20 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, background: 'var(--bg-card)', border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '8px 14px' }}>
          <Filter size={14} color="var(--text-muted)" />
          <select value={source} onChange={e => setSource(e.target.value)}
            style={{ border: 'none', background: 'transparent', fontSize: 13, color: 'var(--text)', outline: 'none', cursor: 'pointer' }}>
            <option value="">All Sources</option>
            <option value="BANK">BANK</option>
            <option value="ERP">ERP</option>
          </select>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, background: 'var(--bg-card)', border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '8px 14px' }}>
          <select value={status} onChange={e => setStatus(e.target.value)}
            style={{ border: 'none', background: 'transparent', fontSize: 13, color: 'var(--text)', outline: 'none', cursor: 'pointer' }}>
            <option value="">All Statuses</option>
            <option value="MATCHED">MATCHED</option>
            <option value="UNMATCHED">UNMATCHED</option>
            <option value="PARTIAL">PARTIAL</option>
            <option value="EXCEPTION">EXCEPTION</option>
          </select>
        </div>
        <div style={{ fontSize: 13, color: 'var(--text-muted)', display: 'flex', alignItems: 'center' }}>
          {txns.length} records
        </div>
      </div>

      <div className="card" style={{ padding: 0 }}>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Ref ID</th>
                <th>Source</th>
                <th>Counterparty</th>
                <th>Description</th>
                <th>Amount (INR)</th>
                <th>Date</th>
                <th>Status</th>
                <th>Matched With</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr><td colSpan={8} style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>Loading...</td></tr>
              ) : txns.length === 0 ? (
                <tr><td colSpan={8} style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>
                  No transactions found. Seed data from the Dashboard.
                </td></tr>
              ) : (
                txns.map(t => (
                  <tr key={t.ref_id}>
                    <td className="mono" style={{ fontSize: 12 }}>{t.ref_id}</td>
                    <td>
                      <span className={`badge ${t.source === 'BANK' ? 'badge-matched' : 'badge-unmatched'}`}>
                        {t.source}
                      </span>
                    </td>
                    <td style={{ maxWidth: 140, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', fontSize: 13 }}>
                      {t.counterparty}
                    </td>
                    <td style={{ maxWidth: 160, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', fontSize: 12, color: 'var(--text-muted)' }}>
                      {t.description}
                    </td>
                    <td className="amount">₹{fmt(t.amount)}</td>
                    <td style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                      {t.txn_date ? new Date(t.txn_date).toLocaleDateString('en-IN') : '—'}
                    </td>
                    <td>
                      <span className={`badge badge-${t.status?.toLowerCase()}`}>
                        {t.status}
                      </span>
                    </td>
                    <td className="mono" style={{ fontSize: 11, color: 'var(--text-muted)' }}>
                      {t.matched_with || '—'}
                    </td>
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
