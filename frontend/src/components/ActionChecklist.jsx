import React, { useState } from 'react'
import { CheckSquare, Square, CheckCircle2, XCircle, AlertTriangle, Lightbulb } from 'lucide-react'

function CheckItem({ issue, index }) {
  const [checked, setChecked] = useState(false)

  const severityColors = {
    critical: '#fb7185',
    warning:  '#fbbf24',
    info:     '#22d3ee',
    pass:     '#34d399',
  }

  const color = severityColors[issue.severity] || '#64748b'

  return (
    <div
      id={`checklist-item-${index}`}
      className="flex items-start gap-4 p-4 rounded-xl transition-all duration-200 cursor-pointer group"
      style={{
        background: checked ? 'rgba(16,185,129,0.04)' : 'rgba(255,255,255,0.02)',
        border: checked ? '1px solid rgba(16,185,129,0.15)' : '1px solid rgba(255,255,255,0.05)',
        opacity: checked ? 0.6 : 1,
      }}
      onClick={() => setChecked(!checked)}
    >
      <div className="mt-0.5 transition-transform group-hover:scale-110 flex-shrink-0">
        {checked
          ? <CheckSquare size={18} style={{ color: '#34d399' }} />
          : <Square size={18} style={{ color }} />
        }
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-sm font-semibold" style={{ color: checked ? '#475569' : '#e2e8f0', textDecoration: checked ? 'line-through' : 'none' }}>
            {issue.category}
          </span>
          <span className="text-xs px-2 py-0.5 rounded-full font-medium"
                style={{ background: `${color}18`, color, border: `1px solid ${color}30` }}>
            {issue.severity}
          </span>
        </div>
        <p className="text-sm mt-1" style={{ color: checked ? '#334155' : '#64748b' }}>
          {issue.message}
        </p>
        {issue.recommendation && !checked && (
          <p className="text-xs mt-2 flex items-center gap-1" style={{ color: '#818cf8' }}>
            <Lightbulb size={11} />
            {issue.recommendation}
          </p>
        )}
      </div>
    </div>
  )
}

export default function ActionChecklist({ issues, notes, validation, keywords }) {
  const [completedNotes, setCompletedNotes] = useState(new Set())

  const toggleNote = (i) => {
    setCompletedNotes(prev => {
      const next = new Set(prev)
      next.has(i) ? next.delete(i) : next.add(i)
      return next
    })
  }

  const actionableIssues = (issues || []).filter(i => i.severity !== 'pass')
  const totalChecks = (validation?.checks || [])

  return (
    <div className="glass-card p-8">
      <h2 className="text-2xl font-bold mb-2" style={{ color: '#f1f5f9' }}>
        ✅ Action Checklist
      </h2>
      <p className="text-sm mb-8" style={{ color: '#475569' }}>
        Click each item to mark it as done. Fix them in order of severity.
      </p>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-10">

        {/* Left: Issues */}
        <div>
          <h3 className="text-xs font-semibold mb-4 uppercase tracking-wider" style={{ color: '#475569' }}>
            🔧 Issues to Fix ({actionableIssues.length})
          </h3>
          <div className="space-y-2">
            {actionableIssues.length === 0 && (
              <p className="text-sm" style={{ color: '#334155' }}>All clear! No action needed. 🎉</p>
            )}
            {actionableIssues.map((issue, i) => (
              <CheckItem key={i} issue={issue} index={i} />
            ))}
          </div>
        </div>

        {/* Right: Improvements + Validation */}
        <div className="space-y-8">

          {/* AI improvement notes */}
          {notes?.length > 0 && (
            <div>
              <h3 className="text-xs font-semibold mb-4 uppercase tracking-wider" style={{ color: '#475569' }}>
                ✨ AI Optimization Notes ({notes.length})
              </h3>
              <div className="space-y-2">
                {notes.map((note, i) => (
                  <div
                    key={i}
                    id={`note-${i}`}
                    onClick={() => toggleNote(i)}
                    className="flex items-start gap-3 p-3 rounded-xl cursor-pointer transition-all duration-200 group"
                    style={{
                      background: completedNotes.has(i) ? 'rgba(16,185,129,0.04)' : 'rgba(139,92,246,0.05)',
                      border: completedNotes.has(i) ? '1px solid rgba(16,185,129,0.15)' : '1px solid rgba(139,92,246,0.1)',
                      opacity: completedNotes.has(i) ? 0.5 : 1,
                    }}
                  >
                    <div className="mt-0.5 flex-shrink-0 group-hover:scale-110 transition-transform">
                      {completedNotes.has(i)
                        ? <CheckSquare size={16} style={{ color: '#34d399' }} />
                        : <Square size={16} style={{ color: '#a78bfa' }} />
                      }
                    </div>
                    <p className="text-sm" style={{ color: completedNotes.has(i) ? '#334155' : '#94a3b8', textDecoration: completedNotes.has(i) ? 'line-through' : 'none' }}>
                      {note}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Supervisor validation checks */}
          {totalChecks.length > 0 && (
            <div>
              <h3 className="text-xs font-semibold mb-4 uppercase tracking-wider" style={{ color: '#475569' }}>
                🔬 Quality Gate ({totalChecks.filter(c => c.passed).length}/{totalChecks.length} passed)
              </h3>
              <div className="space-y-2">
                {totalChecks.map((check, i) => (
                  <div key={i} className="flex items-center gap-3 p-3 rounded-xl"
                       style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)' }}>
                    {check.passed
                      ? <CheckCircle2 size={16} style={{ color: '#34d399' }} />
                      : <XCircle size={16} style={{ color: '#fb7185' }} />
                    }
                    <div>
                      <div className="text-sm font-medium" style={{ color: '#e2e8f0' }}>{check.check_name}</div>
                      <div className="text-xs" style={{ color: '#475569' }}>{check.detail}</div>
                    </div>
                  </div>
                ))}
              </div>

              {validation && (
                <div className="mt-4 flex items-center justify-between p-4 rounded-xl"
                     style={{
                       background: validation.final_verdict === 'approved' ? 'rgba(16,185,129,0.06)' : 'rgba(244,63,94,0.06)',
                       border: `1px solid ${validation.final_verdict === 'approved' ? 'rgba(16,185,129,0.2)' : 'rgba(244,63,94,0.2)'}`,
                     }}>
                  <div>
                    <div className="text-sm font-bold" style={{ color: validation.final_verdict === 'approved' ? '#34d399' : '#fb7185' }}>
                      Supervisor Verdict: {validation.final_verdict.toUpperCase()}
                    </div>
                    {validation.revision_notes && (
                      <div className="text-xs mt-1" style={{ color: '#64748b' }}>{validation.revision_notes}</div>
                    )}
                  </div>
                  <div className="text-2xl font-bold" style={{ color: validation.final_verdict === 'approved' ? '#34d399' : '#fb7185' }}>
                    {Math.round(validation.quality_score)}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Semantic gaps */}
          {keywords?.semantic_gaps?.length > 0 && (
            <div>
              <h3 className="text-xs font-semibold mb-4 uppercase tracking-wider" style={{ color: '#475569' }}>
                🕳️ Semantic Gaps to Address
              </h3>
              <div className="space-y-1.5">
                {keywords.semantic_gaps.slice(0, 5).map((gap, i) => (
                  <div key={i} className="flex items-start gap-2 p-3 rounded-lg"
                       style={{ background: 'rgba(245,158,11,0.05)', border: '1px solid rgba(245,158,11,0.1)' }}>
                    <AlertTriangle size={13} className="mt-0.5 flex-shrink-0" style={{ color: '#fbbf24' }} />
                    <span className="text-sm" style={{ color: '#94a3b8' }}>{gap}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
