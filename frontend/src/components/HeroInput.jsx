import React, { useState } from 'react'
import { Search, Globe, RotateCcw, Loader2, ChevronRight } from 'lucide-react'

const EXAMPLE_URLS = [
  'https://vercel.com',
  'https://tailwindcss.com',
  'https://fastapi.tiangolo.com',
]

export default function HeroInput({ onAudit, onReset, isRunning, isDone }) {
  const [url, setUrl] = useState('')
  const [error, setError] = useState('')

  const validate = (val) => {
    if (!val.trim()) return 'Please enter a URL'
    if (!val.startsWith('http://') && !val.startsWith('https://')) return 'URL must start with https://'
    return ''
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    const err = validate(url)
    if (err) { setError(err); return }
    setError('')
    onAudit(url.trim())
  }

  const handleReset = () => {
    setUrl('')
    setError('')
    onReset()
  }

  const setExample = (u) => {
    setUrl(u)
    setError('')
  }

  return (
    <div className="glass-card p-8" style={{ maxWidth: '760px', margin: '0 auto' }}>
      <form onSubmit={handleSubmit}>
        <div className="flex gap-3">
          {/* Icon */}
          <div className="flex items-center pl-4 pr-2 pointer-events-none" style={{ position: 'relative' }}>
            <Globe size={20} style={{ color: 'var(--text-muted)', position: 'absolute', left: '16px', top: '50%', transform: 'translateY(-50%)' }} />
          </div>

          <div className="relative flex-1">
            <Globe size={18} className="absolute left-4 top-1/2 -translate-y-1/2" style={{ color: 'var(--text-muted)' }} />
            <input
              id="url-input"
              type="url"
              className="url-input"
              style={{ paddingLeft: '44px' }}
              placeholder="https://your-website.com"
              value={url}
              onChange={e => { setUrl(e.target.value); setError('') }}
              disabled={isRunning}
              autoComplete="off"
              autoFocus
            />
          </div>

          {isDone ? (
            <button
              type="button"
              id="reset-btn"
              onClick={handleReset}
              className="btn-primary flex items-center gap-2 whitespace-nowrap"
              style={{ background: 'rgba(255,255,255,0.08)', boxShadow: 'none', border: '1px solid rgba(255,255,255,0.12)' }}
            >
              <RotateCcw size={16} />
              New Audit
            </button>
          ) : (
            <button
              type="submit"
              id="audit-btn"
              className="btn-primary flex items-center gap-2 whitespace-nowrap"
              disabled={isRunning}
            >
              {isRunning ? (
                <><Loader2 size={16} className="animate-spin" /> Running…</>
              ) : (
                <><Search size={16} /> Audit Site</>
              )}
            </button>
          )}
        </div>

        {error && (
          <p className="mt-3 text-sm" style={{ color: 'var(--accent-rose)' }}>⚠ {error}</p>
        )}
      </form>

      {/* Example URLs */}
      {!isRunning && !isDone && (
        <div className="mt-5 flex flex-wrap items-center gap-2">
          <span className="text-xs font-medium" style={{ color: 'var(--text-muted)' }}>Try an example:</span>
          {EXAMPLE_URLS.map(u => (
            <button
              key={u}
              id={`example-${u.replace(/[^a-z0-9]/gi, '-')}`}
              onClick={() => setExample(u)}
              className="flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium transition-all duration-200 hover:scale-105"
              style={{ background: 'rgba(139,92,246,0.1)', border: '1px solid rgba(139,92,246,0.25)', color: '#a78bfa' }}
            >
              <ChevronRight size={12} />
              {u.replace('https://', '')}
            </button>
          ))}
        </div>
      )}

      {/* Status pill */}
      {isRunning && (
        <div className="mt-4 flex items-center gap-2">
          <div className="w-2 h-2 rounded-full pulse-ring" style={{ background: 'var(--accent-violet)' }} />
          <span className="text-sm" style={{ color: 'var(--accent-violet)' }}>
            Agents are analysing your website…
          </span>
        </div>
      )}
    </div>
  )
}
