import { useState } from 'react'
import { Bot, Wrench, Brain, FileCheck, AlertTriangle, Play, ChevronDown, ChevronUp } from 'lucide-react'
import axios from 'axios'

const TOOL_ICONS = {
  fetch_unmatched_transactions: '📥',
  attempt_match: '🔗',
  flag_exception: '⚠️',
  generate_reconciliation_report: '📋'
}

const TOOL_LABELS = {
  fetch_unmatched_transactions: 'Fetch Transactions',
  attempt_match: 'Attempt Match',
  flag_exception: 'Flag Exception',
  generate_reconciliation_report: 'Generate Report'
}

function ToolCallCard({ step }) {
  const [expanded, setExpanded] = useState(false)
  const { tool, input, result } = step

  return (
    <div style={{
      background: 'rgba(255,255,255,0.04)',
      border: '1px solid rgba(255,255,255,0.08)',
      borderRadius: 10,
      padding: '12px 16px',
      marginBottom: 10
    }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', cursor: 'pointer' }}
        onClick={() => setExpanded(!expanded)}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <span style={{ fontSize: 16 }}>{TOOL_ICONS[tool] || '🔧'}</span>
          <div>
            <div style={{ fontSize: 13, fontWeight: 500, color: '#10B981' }}>{TOOL_LABELS[tool] || tool}</div>
            {tool === 'attempt_match' && input.bank_ref && (
              <div style={{ fontSize: 11, fontFamily: 'DM Mono, monospace', color: 'rgba(255,255,255,0.4)', marginTop: 2 }}>
                {input.bank_ref} ↔ {input.erp_ref}
                {input.confidence && <span style={{ color: '#FBBF24', marginLeft: 8 }}>{Math.round(input.confidence * 100)}% confidence</span>}
              </div>
            )}
            {tool === 'flag_exception' && (
              <div style={{ fontSize: 11, fontFamily: 'DM Mono, monospace', color: '#F87171', marginTop: 2 }}>
                {input.ref_id} · {input.severity}
              </div>
            )}
            {tool === 'fetch_unmatched_transactions' && (
              <div style={{ fontSize: 11, color: 'rgba(255,255,255,0.4)', marginTop: 2 }}>
                Source: {input.source} · {result?.count ?? 0} records
              </div>
            )}
          </div>
        </div>
        <div style={{ color: 'rgba(255,255,255,0.3)', fontSize: 12 }}>
          {expanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
        </div>
      </div>
      {expanded && (
        <div style={{ marginTop: 12, borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: 12 }}>
          {input.match_reason && (
            <div style={{ fontSize: 12, color: 'rgba(255,255,255,0.6)', marginBottom: 8 }}>
              <span style={{ color: 'rgba(255,255,255,0.3)' }}>Reason: </span>{input.match_reason}
            </div>
          )}
          {input.reason && (
            <div style={{ fontSize: 12, color: '#FCA5A5', marginBottom: 8 }}>
              <span style={{ color: 'rgba(255,255,255,0.3)' }}>Exception: </span>{input.reason}
            </div>
          )}
          <pre style={{
            fontSize: 11, fontFamily: 'DM Mono, monospace',
            color: 'rgba(255,255,255,0.4)', overflow: 'auto',
            maxHeight: 160, background: 'rgba(0,0,0,0.2)',
            borderRadius: 6, padding: '8px 10px'
          }}>
            {JSON.stringify(result, null, 2)}
          </pre>
        </div>
      )}
    </div>
  )
}

export default function AgentRun() {
  const [running, setRunning] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const run = async () => {
    setRunning(true)
    setResult(null)
    setError(null)
    try {
      const res = await axios.post('/api/agent/run')
      setResult(res.data)
    } catch (e) {
      setError(e.response?.data?.detail || 'Error running agent. Make sure you seeded transactions first.')
    }
    setRunning(false)
  }

  const thoughts = result?.agent_steps?.filter(s => s.type === 'thought') || []
  const toolCalls = result?.agent_steps?.filter(s => s.type === 'tool_call') || []
  const report = result?.final_report

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
        <div>
          <div className="page-title">AI Reconciliation Agent</div>
          <div className="page-sub">Autonomous tool-calling agent · Claude claude-sonnet-4-20250514 · Fintech-grade logic</div>
        </div>
        <button className="btn btn-primary" onClick={run} disabled={running}>
          {running ? (
            <><div className="spinner" style={{ width: 14, height: 14 }} /> Running Agent...</>
          ) : (
            <><Play size={14} /> Run Agent</>
          )}
        </button>
      </div>

      {error && (
        <div style={{
          background: '#FEF2F2', border: '1px solid #FECACA',
          borderRadius: 10, padding: '14px 18px', marginBottom: 20,
          color: '#7F1D1D', fontSize: 13, display: 'flex', gap: 10, alignItems: 'center'
        }}>
          <AlertTriangle size={16} color="#DC2626" /> {error}
        </div>
      )}

      {!result && !running && (
        <div className="agent-panel" style={{ textAlign: 'center', padding: 60 }}>
          <Bot size={40} style={{ color: '#FBBF24', margin: '0 auto 16px' }} />
          <div style={{ fontSize: 16, fontWeight: 500, marginBottom: 8 }}>Agent Ready</div>
          <div style={{ fontSize: 13, color: 'rgba(255,255,255,0.4)', maxWidth: 420, margin: '0 auto' }}>
            The AI agent will autonomously fetch transactions, analyze them,
            attempt matches using financial rules, flag exceptions, and generate an audit-ready report.
          </div>
          <div style={{ marginTop: 24, fontSize: 12, color: 'rgba(255,255,255,0.25)' }}>
            Seed transactions on Dashboard first, then click Run Agent
          </div>
        </div>
      )}

      {running && (
        <div className="agent-panel" style={{ textAlign: 'center', padding: 60 }}>
          <div className="spinner" style={{ width: 36, height: 36, margin: '0 auto 20px' }} />
          <div style={{ fontSize: 15, fontWeight: 500, color: '#FBBF24' }}>Agent is working...</div>
          <div style={{ fontSize: 13, color: 'rgba(255,255,255,0.4)', marginTop: 8 }}>
            Fetching transactions → Analyzing → Matching → Reporting
          </div>
        </div>
      )}

      {result && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>
          {/* Left: Agent steps */}
          <div>
            <div className="agent-panel">
              <div style={{ fontSize: 12, fontWeight: 600, letterSpacing: '0.8px', textTransform: 'uppercase', color: 'rgba(255,255,255,0.3)', marginBottom: 16 }}>
                Agent Execution Trace
              </div>

              {/* Summary stats */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 10, marginBottom: 20 }}>
                {[
                  { label: 'Matched', val: result.matched, color: '#10B981' },
                  { label: 'Partial', val: result.partial, color: '#FBBF24' },
                  { label: 'Exceptions', val: result.exceptions, color: '#F87171' },
                ].map(s => (
                  <div key={s.label} style={{
                    background: 'rgba(255,255,255,0.04)', borderRadius: 8,
                    padding: '12px 14px', textAlign: 'center'
                  }}>
                    <div style={{ fontSize: 22, fontWeight: 600, color: s.color }}>{s.val}</div>
                    <div style={{ fontSize: 11, color: 'rgba(255,255,255,0.35)', marginTop: 2 }}>{s.label}</div>
                  </div>
                ))}
              </div>

              {/* Agent thoughts */}
              {thoughts.length > 0 && (
                <div style={{ marginBottom: 16 }}>
                  <div style={{ fontSize: 11, color: 'rgba(255,255,255,0.3)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.6px' }}>Agent Reasoning</div>
                  {thoughts.map((t, i) => (
                    <div key={i} style={{
                      fontSize: 13, color: 'rgba(255,255,255,0.6)', lineHeight: 1.6,
                      background: 'rgba(251,191,36,0.05)', borderLeft: '2px solid rgba(251,191,36,0.3)',
                      padding: '10px 14px', borderRadius: '0 8px 8px 0', marginBottom: 10
                    }}>
                      {t.content}
                    </div>
                  ))}
                </div>
              )}

              {/* Tool calls */}
              <div style={{ fontSize: 11, color: 'rgba(255,255,255,0.3)', marginBottom: 10, textTransform: 'uppercase', letterSpacing: '0.6px' }}>
                Tool Calls ({toolCalls.length})
              </div>
              <div style={{ maxHeight: 400, overflowY: 'auto', paddingRight: 4 }}>
                {toolCalls.map((step, i) => <ToolCallCard key={i} step={step} />)}
              </div>
            </div>
          </div>

          {/* Right: Final Report */}
          <div>
            <div className="agent-panel">
              <div style={{ fontSize: 12, fontWeight: 600, letterSpacing: '0.8px', textTransform: 'uppercase', color: 'rgba(255,255,255,0.3)', marginBottom: 16 }}>
                Audit Report
              </div>

              {report ? (
                <>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, marginBottom: 16 }}>
                    {[
                      { l: 'Report ID', v: report.report_id },
                      { l: 'Generated', v: new Date(report.generated_at).toLocaleTimeString() },
                      { l: 'Total Reconciled', v: `₹${(report.total_amount_reconciled || 0).toLocaleString('en-IN')}` },
                      { l: 'Match Rate', v: report.matched_count + report.unmatched_count > 0 ? Math.round((report.matched_count / (report.matched_count + report.unmatched_count + report.exception_count)) * 100) + '%' : 'N/A' },
                    ].map(item => (
                      <div key={item.l} style={{ background: 'rgba(255,255,255,0.04)', borderRadius: 8, padding: '10px 12px' }}>
                        <div style={{ fontSize: 10, color: 'rgba(255,255,255,0.3)', textTransform: 'uppercase', letterSpacing: '0.5px' }}>{item.l}</div>
                        <div style={{ fontSize: 14, fontWeight: 500, marginTop: 4, fontFamily: item.l === 'Report ID' ? 'DM Mono, monospace' : 'inherit', color: 'rgba(255,255,255,0.85)' }}>{item.v}</div>
                      </div>
                    ))}
                  </div>

                  <div className="report-section">
                    <h4>Key Findings</h4>
                    <ul style={{ listStyle: 'none' }}>
                      {(report.key_findings || []).map((f, i) => <li key={i}>{f}</li>)}
                    </ul>
                  </div>

                  <div className="report-section" style={{ marginTop: 12 }}>
                    <h4>Recommendations</h4>
                    <ul style={{ listStyle: 'none' }}>
                      {(report.recommendations || []).map((r, i) => <li key={i}>{r}</li>)}
                    </ul>
                  </div>
                </>
              ) : (
                <div style={{ fontSize: 13, color: 'rgba(255,255,255,0.4)', padding: '20px 0' }}>
                  No final report generated. Agent may have stopped early.
                </div>
              )}

              <div style={{ marginTop: 20, paddingTop: 16, borderTop: '1px solid rgba(255,255,255,0.08)' }}>
                <div style={{ fontSize: 11, color: 'rgba(255,255,255,0.3)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.6px' }}>Agent Summary</div>
                <div style={{ fontSize: 13, color: 'rgba(255,255,255,0.6)', lineHeight: 1.7 }}>
                  {result.agent_summary}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
