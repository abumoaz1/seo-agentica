import React, { useState } from 'react'
import { Copy, CheckCheck, Code2, Tag } from 'lucide-react'

export default function SchemaEditor({ schema, schemaType }) {
  const [copied, setCopied] = useState(false)

  // schema can be a Dict (object) from the fixed backend, or a legacy string
  let pretty = ''
  try {
    if (typeof schema === 'object' && schema !== null) {
      // New format: already a parsed JSON object — just stringify it
      pretty = JSON.stringify(schema, null, 2)
    } else if (typeof schema === 'string') {
      // Legacy/fallback: strip any <script> tags and re-pretty-print
      const cleaned = schema.replace(/<\/?script[^>]*>/gi, '').trim()
      pretty = JSON.stringify(JSON.parse(cleaned), null, 2)
    }
  } catch {
    pretty = typeof schema === 'string' ? schema : JSON.stringify(schema)
  }

  const handleCopy = async () => {
    await navigator.clipboard.writeText(pretty)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  // Simple syntax highlighting
  const highlight = (code) => {
    return code
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      // Strings
      .replace(/"([^"\\]|\\.)*"/g, m => `<span style="color:#34d399">${m}</span>`)
      // Keys (override string color for keys)
      .replace(/<span style="color:#34d399">"([^"]+)"<\/span>(\s*:)/g,
               '<span style="color:#67e8f9">"$1"</span>$2')
      // Numbers & booleans
      .replace(/\b(\d+\.?\d*)\b/g, '<span style="color:#fbbf24">$1</span>')
      .replace(/\b(true|false|null)\b/g, '<span style="color:#f472b6">$1</span>')
      // Punctuation
      .replace(/([{}[\],])/g, '<span style="color:#475569">$1</span>')
  }

  return (
    <div className="glass-card p-6 flex flex-col gap-4">
      {/* Header */}
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div className="flex items-center gap-3">
          <h2 className="text-xl font-bold" style={{ color: '#f1f5f9' }}>
            🧩 JSON-LD Schema
          </h2>
          {schemaType && (
            <span className="flex items-center gap-1 px-3 py-1 rounded-full text-xs font-semibold"
                  style={{ background: 'rgba(6,182,212,0.1)', border: '1px solid rgba(6,182,212,0.25)', color: '#22d3ee' }}>
              <Tag size={11} />
              @type: {schemaType}
            </span>
          )}
        </div>

        <button
          id="copy-schema-btn"
          onClick={handleCopy}
          className="flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium transition-all duration-200"
          style={{
            background: copied ? 'rgba(16,185,129,0.15)' : 'rgba(255,255,255,0.06)',
            border: copied ? '1px solid rgba(16,185,129,0.3)' : '1px solid rgba(255,255,255,0.1)',
            color: copied ? '#34d399' : '#94a3b8',
          }}
        >
          {copied ? <><CheckCheck size={15} /> Copied!</> : <><Copy size={15} /> Copy Schema</>}
        </button>
      </div>

      {/* Usage tip */}
      <p className="text-xs" style={{ color: '#475569' }}>
        Paste this inside a{' '}
        <code className="px-1.5 py-0.5 rounded text-xs" style={{ background: 'rgba(255,255,255,0.06)', color: '#818cf8' }}>
          {'<script type="application/ld+json">'}
        </code>{' '}
        tag in your page <code style={{ color: '#818cf8' }}>{'<head>'}</code>.
      </p>

      {/* Code block */}
      <div className="terminal overflow-x-auto" style={{ maxHeight: '400px' }}>
        {pretty ? (
          <pre
            className="text-xs leading-relaxed"
            style={{ whiteSpace: 'pre-wrap', wordBreak: 'break-word' }}
            dangerouslySetInnerHTML={{ __html: highlight(pretty) }}
          />
        ) : (
          <span style={{ color: '#334155' }}>No schema generated.</span>
        )}
      </div>
    </div>
  )
}
