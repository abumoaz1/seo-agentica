import React from 'react'
import { AlertTriangle, Info, CheckCircle2, XCircle, Image, Link, Type, AlignLeft, FileText } from 'lucide-react'

// ── Circular Score Ring ──────────────────────────────────────────────────────
function ScoreRing({ score, label, size = 100, strokeWidth = 8, color }) {
  const radius = (size - strokeWidth) / 2
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (score / 100) * circumference

  const getColor = (s) => {
    if (s >= 80) return '#10b981'
    if (s >= 60) return '#f59e0b'
    if (s >= 40) return '#f97316'
    return '#f43f5e'
  }

  const ringColor = color || getColor(score)

  return (
    <div className="flex flex-col items-center gap-2">
      <div className="score-ring">
        <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke="rgba(255,255,255,0.05)"
            strokeWidth={strokeWidth}
          />
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke={ringColor}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
            style={{ transition: 'stroke-dashoffset 1s ease', filter: `drop-shadow(0 0 6px ${ringColor}80)` }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-xl font-bold" style={{ color: ringColor }}>{Math.round(score)}</span>
        </div>
      </div>
      <span className="text-xs font-medium text-center" style={{ color: '#64748b', maxWidth: `${size}px` }}>{label}</span>
    </div>
  )
}

// ── Severity Badge ───────────────────────────────────────────────────────────
function SeverityBadge({ severity }) {
  const cls = {
    critical: 'badge-critical',
    warning:  'badge-warning',
    info:     'badge-info',
    pass:     'badge-pass',
  }
  const icons = {
    critical: <XCircle size={10} />,
    warning:  <AlertTriangle size={10} />,
    info:     <Info size={10} />,
    pass:     <CheckCircle2 size={10} />,
  }
  return (
    <span className={`${cls[severity] || 'badge-info'} inline-flex items-center gap-1`}>
      {icons[severity]} {severity}
    </span>
  )
}

// ── Stat Pill ────────────────────────────────────────────────────────────────
function StatPill({ icon: Icon, label, value, color = '#64748b' }) {
  return (
    <div className="flex items-center gap-2 px-3 py-2 rounded-lg" style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.06)' }}>
      <Icon size={14} style={{ color }} />
      <div>
        <div className="text-xs" style={{ color: '#475569' }}>{label}</div>
        <div className="text-sm font-semibold" style={{ color: '#e2e8f0' }}>{value}</div>
      </div>
    </div>
  )
}

// ── Main Component ───────────────────────────────────────────────────────────
export default function AuditDashboard({ audit, crawl, keywords }) {
  const scores = [
    { score: audit.overall_score,  label: 'Overall Score',  color: null },
    { score: audit.title_score,    label: 'Title',          color: '#a78bfa' },
    { score: audit.meta_score,     label: 'Meta Desc',      color: '#67e8f9' },
    { score: audit.heading_score,  label: 'Headings',       color: '#34d399' },
    { score: audit.image_score,    label: 'Images',         color: '#fbbf24' },
    { score: audit.links_score,    label: 'Links',          color: '#f472b6' },
  ]

  const sortedIssues = [...(audit.issues || [])].sort((a, b) => {
    const order = { critical: 0, warning: 1, info: 2, pass: 3 }
    return (order[a.severity] ?? 9) - (order[b.severity] ?? 9)
  })

  return (
    <div className="glass-card p-8">
      <h2 className="text-2xl font-bold mb-8" style={{ color: '#f1f5f9' }}>
        🔍 SEO Audit Dashboard
      </h2>

      {/* Score rings row */}
      <div className="flex flex-wrap justify-center gap-8 mb-10 pb-8"
           style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
        {scores.map(s => (
          <ScoreRing key={s.label} score={s.score} label={s.label} color={s.color} size={s.label === 'Overall Score' ? 120 : 90} strokeWidth={s.label === 'Overall Score' ? 10 : 7} />
        ))}
      </div>

      {/* Quick stats */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3 mb-8">
        <StatPill icon={FileText} label="Word Count"    value={crawl.word_count.toLocaleString()} color="#818cf8" />
        <StatPill icon={Type}     label="Images"        value={`${crawl.image_count} (${crawl.images_missing_alt} no alt)`} color="#fbbf24" />
        <StatPill icon={Link}     label="Internal Links" value={crawl.internal_links} color="#34d399" />
        <StatPill icon={Link}     label="External Links" value={crawl.external_links} color="#67e8f9" />
        <StatPill icon={Info}     label="Load Time"     value={`${crawl.load_time_ms}ms`} color="#f472b6" />
      </div>

      {/* Issues list */}
      <div>
        <h3 className="text-sm font-semibold mb-4" style={{ color: '#64748b', letterSpacing: '0.05em', textTransform: 'uppercase' }}>
          Issues Found ({sortedIssues.length})
        </h3>
        <div className="space-y-2">
          {sortedIssues.length === 0 && (
            <p className="text-sm" style={{ color: '#334155' }}>No issues detected 🎉</p>
          )}
          {sortedIssues.map((issue, i) => (
            <div key={i} id={`issue-${i}`}
                 className="flex flex-wrap items-start gap-3 p-4 rounded-xl transition-colors"
                 style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)' }}>
              <SeverityBadge severity={issue.severity} />
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="text-sm font-medium" style={{ color: '#e2e8f0' }}>{issue.category}</span>
                  {issue.current_value && (
                    <code className="text-xs px-2 py-0.5 rounded" style={{ background: 'rgba(255,255,255,0.06)', color: '#94a3b8' }}>
                      {issue.current_value.slice(0, 60)}{issue.current_value.length > 60 ? '…' : ''}
                    </code>
                  )}
                </div>
                <p className="text-sm mt-1" style={{ color: '#64748b' }}>{issue.message}</p>
                {issue.recommendation && (
                  <p className="text-xs mt-1.5 font-medium" style={{ color: '#818cf8' }}>
                    💡 {issue.recommendation}
                  </p>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Keyword clusters */}
      {keywords?.keyword_clusters?.length > 0 && (
        <div className="mt-8 pt-8" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
          <h3 className="text-sm font-semibold mb-4" style={{ color: '#64748b', letterSpacing: '0.05em', textTransform: 'uppercase' }}>
            🧠 Keyword Clusters
          </h3>
          <div className="flex flex-wrap gap-3">
            {keywords.keyword_clusters.map((cluster, i) => (
              <div key={i} className="p-4 rounded-xl flex-1 min-w-56"
                   style={{ background: 'rgba(139,92,246,0.06)', border: '1px solid rgba(139,92,246,0.15)' }}>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-semibold" style={{ color: '#c4b5fd' }}>{cluster.primary_keyword}</span>
                  <span className="text-xs px-2 py-0.5 rounded-full"
                        style={{ background: 'rgba(139,92,246,0.15)', color: '#a78bfa' }}>
                    {cluster.search_intent}
                  </span>
                </div>
                <div className="flex flex-wrap gap-1">
                  {cluster.related_keywords.slice(0, 4).map((kw, j) => (
                    <span key={j} className="text-xs px-2 py-0.5 rounded"
                          style={{ background: 'rgba(255,255,255,0.05)', color: '#64748b' }}>
                      {kw}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
