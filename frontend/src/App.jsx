import React, { useState, useRef, useEffect } from 'react'
import HeroInput from './components/HeroInput'
import AgentTerminal from './components/AgentTerminal'
import AuditDashboard from './components/AuditDashboard'
import SearchPreview from './components/SearchPreview'
import SchemaEditor from './components/SchemaEditor'
import ActionChecklist from './components/ActionChecklist'
import { Zap } from 'lucide-react'

export default function App() {
  const [status, setStatus] = useState('idle')  // idle | crawling | running | done | error
  const [logs, setLogs] = useState([])
  const [report, setReport] = useState(null)
  const [error, setError] = useState(null)
  const eventSourceRef = useRef(null)

  // Cleanup SSE on unmount
  useEffect(() => {
    return () => { if (eventSourceRef.current) eventSourceRef.current.close() }
  }, [])

  const handleAudit = (url) => {
    // Reset state
    setLogs([])
    setReport(null)
    setError(null)
    setStatus('crawling')

    // Open SSE stream
    const encodedUrl = encodeURIComponent(url)
    const es = new EventSource(`/api/stream?url=${encodedUrl}`)
    eventSourceRef.current = es

    es.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data)

        if (data.type === 'log') {
          setLogs(prev => [...prev, data.message])
          if (status !== 'running') setStatus('running')
        }

        if (data.type === 'complete') {
          setReport(data.report)
          setStatus('done')
          es.close()
        }

        if (data.type === 'error') {
          setError(data.message)
          setStatus('error')
          es.close()
        }

        if (data.type === 'done') {
          es.close()
        }
      } catch (err) {
        console.error('SSE parse error', err)
      }
    }

    es.onerror = () => {
      setError('Connection to backend lost. Is the FastAPI server running?')
      setStatus('error')
      es.close()
    }
  }

  const handleReset = () => {
    if (eventSourceRef.current) eventSourceRef.current.close()
    setStatus('idle')
    setLogs([])
    setReport(null)
    setError(null)
  }

  const isRunning = status === 'crawling' || status === 'running'
  const showResults = status === 'done' && report

  return (
    <div className="min-h-screen hero-bg noise dot-grid relative">
      {/* Background glow blobs */}
      <div className="fixed top-0 left-1/4 w-96 h-96 rounded-full pointer-events-none"
           style={{ background: 'radial-gradient(circle, rgba(124,58,237,0.08) 0%, transparent 70%)', filter: 'blur(40px)' }} />
      <div className="fixed bottom-1/4 right-1/4 w-80 h-80 rounded-full pointer-events-none"
           style={{ background: 'radial-gradient(circle, rgba(6,182,212,0.06) 0%, transparent 70%)', filter: 'blur(40px)' }} />

      <div className="relative z-10 max-w-7xl mx-auto px-6 py-12">

        {/* ── Header ──────────────────────────────────────────── */}
        <header className="text-center mb-16 fade-in-up">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full mb-6"
               style={{ background: 'rgba(124,58,237,0.1)', border: '1px solid rgba(124,58,237,0.3)' }}>
            <Zap size={14} className="text-violet-400" />
            <span className="text-xs font-semibold text-violet-300 tracking-wider uppercase">
              Multi-Agent · Local LLMs · 100% Free
            </span>
          </div>
          <h1 className="text-6xl font-extrabold gradient-text mb-4 leading-tight">
            SEO-Agentica
          </h1>
          <p className="text-xl text-slate-400 max-w-2xl mx-auto leading-relaxed">
            Autonomous SEO audit & optimization powered by a team of specialized local AI agents.
            <span className="text-slate-300"> No subscriptions. No data leaks. Runs on your machine.</span>
          </p>
        </header>

        {/* ── Hero Input ──────────────────────────────────────── */}
        <div className="mb-12 fade-in-up" style={{ animationDelay: '0.1s' }}>
          <HeroInput
            onAudit={handleAudit}
            onReset={handleReset}
            isRunning={isRunning}
            isDone={status === 'done'}
          />
        </div>

        {/* ── Agent Terminal (always show once started) ────────── */}
        {(logs.length > 0 || isRunning) && (
          <div className="mb-10 fade-in-up">
            <AgentTerminal logs={logs} isRunning={isRunning} />
          </div>
        )}

        {/* ── Error State ──────────────────────────────────────── */}
        {status === 'error' && error && (
          <div className="mb-10 glass-card p-6 border-rose-500/30 bg-rose-500/5 fade-in-up">
            <p className="text-rose-400 font-medium">❌ {error}</p>
          </div>
        )}

        {/* ── Results ──────────────────────────────────────────── */}
        {showResults && (
          <div className="space-y-10 fade-in-up">

            {/* SEO Audit Dashboard */}
            <AuditDashboard
              audit={report.audit}
              crawl={report.crawl}
              keywords={report.keywords}
            />

            {/* Two-column: Preview + Schema */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <SearchPreview
                original={{ title: report.crawl.title, description: report.crawl.meta_description }}
                optimized={{ title: report.optimized.new_title, description: report.optimized.new_meta_description }}
                url={report.url}
              />
              <SchemaEditor schema={report.optimized.json_ld_schema} schemaType={report.optimized.schema_type} />
            </div>

            {/* Action Checklist */}
            <ActionChecklist
              issues={report.audit.issues}
              notes={report.optimized.improvement_notes}
              validation={report.validation}
              keywords={report.keywords}
            />
          </div>
        )}
      </div>
    </div>
  )
}
