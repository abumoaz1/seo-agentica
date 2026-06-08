import React, { useEffect, useRef } from 'react'
import { Bot, Cpu, Brain, Sparkles, Shield } from 'lucide-react'

const AGENT_ICONS = {
  'Crawler':    { Icon: Cpu,      color: '#22d3ee' },
  'Auditor':    { Icon: Bot,      color: '#a78bfa' },
  'Semantic':   { Icon: Brain,    color: '#34d399' },
  'Copywriter': { Icon: Sparkles, color: '#fbbf24' },
  'Supervisor': { Icon: Shield,   color: '#f472b6' },
  'Orchestrator': { Icon: Cpu,    color: '#818cf8' },
}

function getAgentStyle(message) {
  for (const [name, style] of Object.entries(AGENT_ICONS)) {
    if (message.includes(`[${name}`)) return style
  }
  return { Icon: null, color: '#64748b' }
}

function getLogColor(message) {
  if (message.startsWith('✅')) return '#34d399'
  if (message.startsWith('❌') || message.startsWith('⚠️')) return '#fb7185'
  if (message.startsWith('🚀') || message.startsWith('📄')) return '#818cf8'
  if (message.startsWith('🌐')) return '#22d3ee'
  if (message.startsWith('🔍')) return '#a78bfa'
  if (message.startsWith('🧠')) return '#34d399'
  if (message.startsWith('✍️')) return '#fbbf24'
  if (message.startsWith('🔬')) return '#f472b6'
  return '#94a3b8'
}

export default function AgentTerminal({ logs, isRunning }) {
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs])

  return (
    <div className="glass-card p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          {/* Traffic-light dots */}
          <div className="flex gap-1.5">
            <div className="w-3 h-3 rounded-full" style={{ background: '#ff5f57' }} />
            <div className="w-3 h-3 rounded-full" style={{ background: '#febc2e' }} />
            <div className="w-3 h-3 rounded-full" style={{ background: '#28c840' }} />
          </div>
          <span className="text-sm font-semibold" style={{ color: '#64748b' }}>
            agent_workspace.log
          </span>
        </div>
        <div className="flex items-center gap-2">
          {isRunning && (
            <div className="flex items-center gap-1.5">
              <div className="w-2 h-2 rounded-full pulse-ring" style={{ background: '#7c3aed' }} />
              <span className="text-xs font-medium" style={{ color: '#a78bfa' }}>LIVE</span>
            </div>
          )}
          <span className="text-xs" style={{ color: 'var(--text-muted)' }}>
            {logs.length} events
          </span>
        </div>
      </div>

      {/* Terminal body */}
      <div className="terminal" id="agent-terminal">
        {logs.length === 0 && (
          <span style={{ color: '#334155' }}>Waiting for agents to start…</span>
        )}
        {logs.map((log, i) => (
          <div
            key={i}
            className="flex items-start gap-3 mb-1"
            style={{ animationDelay: `${i * 0.02}s` }}
          >
            <span style={{ color: '#334155', minWidth: '60px', fontSize: '11px', paddingTop: '1px' }}>
              {String(i + 1).padStart(3, '0')}
            </span>
            <span style={{ color: getLogColor(log), wordBreak: 'break-word', flex: 1 }}>
              {log}
            </span>
          </div>
        ))}
        {isRunning && (
          <div className="flex items-center gap-2 mt-2">
            <span style={{ color: '#334155' }}>{'>>>'}</span>
            <span className="cursor-blink" style={{ color: '#7c3aed' }}>█</span>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Agent legend */}
      <div className="flex flex-wrap gap-3 mt-4">
        {Object.entries(AGENT_ICONS).map(([name, { Icon, color }]) => (
          <div key={name} className="flex items-center gap-1.5">
            <Icon size={12} style={{ color }} />
            <span className="text-xs" style={{ color: '#475569' }}>{name}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
