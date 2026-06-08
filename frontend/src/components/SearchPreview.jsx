import React, { useState } from 'react'
import { Monitor, Smartphone } from 'lucide-react'

function truncate(text, max) {
  if (!text) return ''
  return text.length > max ? text.slice(0, max - 3) + '…' : text
}

function GoogleSnippet({ title, description, url, label }) {
  const favicon = `https://www.google.com/s2/favicons?domain=${url}&sz=16`
  const domain = url ? new URL(url).hostname : 'example.com'
  const breadcrumb = url ? url.replace(/^https?:\/\//, '').split('/').join(' › ') : ''

  return (
    <div>
      <div className="text-xs font-semibold mb-3 px-1"
           style={{ color: '#475569', letterSpacing: '0.05em', textTransform: 'uppercase' }}>
        {label}
      </div>
      <div className="rounded-xl p-4" style={{ background: '#fff', maxWidth: '600px' }}>
        {/* Domain + breadcrumb */}
        <div className="flex items-center gap-2 mb-1">
          <img src={favicon} alt="" width={16} height={16} className="rounded-sm" onError={e => e.target.style.display='none'} />
          <div>
            <div className="text-xs" style={{ color: '#202124', lineHeight: 1.3 }}>{domain}</div>
            <div className="text-xs" style={{ color: '#4d5156', lineHeight: 1.3 }}>{truncate(breadcrumb, 60)}</div>
          </div>
        </div>
        {/* Title */}
        <div className="text-xl leading-snug mt-1" style={{ color: '#1a0dab', fontFamily: 'arial, sans-serif', cursor: 'pointer' }}
             onMouseEnter={e => e.target.style.textDecoration = 'underline'}
             onMouseLeave={e => e.target.style.textDecoration = 'none'}>
          {truncate(title || 'No title', 60)}
        </div>
        {/* Description */}
        <div className="text-sm mt-1 leading-relaxed" style={{ color: '#4d5156', fontFamily: 'arial, sans-serif' }}>
          {truncate(description || 'No meta description — Google will choose a snippet from your page content.', 160)}
        </div>
      </div>
    </div>
  )
}

function MobileSnippet({ title, description, url, label }) {
  const domain = url ? new URL(url).hostname : 'example.com'
  return (
    <div>
      <div className="text-xs font-semibold mb-3 px-1"
           style={{ color: '#475569', letterSpacing: '0.05em', textTransform: 'uppercase' }}>
        {label}
      </div>
      <div className="rounded-xl p-4 max-w-sm" style={{ background: '#fff' }}>
        <div className="text-xs mb-1" style={{ color: '#70757a' }}>{domain}</div>
        <div className="text-lg font-medium leading-tight mb-1" style={{ color: '#1a0dab' }}>
          {truncate(title || 'No title', 55)}
        </div>
        <div className="text-sm leading-relaxed" style={{ color: '#4d5156', fontSize: '13px' }}>
          {truncate(description || 'No meta description.', 130)}
        </div>
      </div>
    </div>
  )
}

export default function SearchPreview({ original, optimized, url }) {
  const [view, setView] = useState('desktop')
  const [side, setSide] = useState('both')

  const PreviewComponent = view === 'desktop' ? GoogleSnippet : MobileSnippet

  const titleLen = (optimized?.title || '').length
  const metaLen  = (optimized?.description || '').length

  return (
    <div className="glass-card p-6 flex flex-col gap-6">
      <div className="flex items-center justify-between flex-wrap gap-4">
        <h2 className="text-xl font-bold" style={{ color: '#f1f5f9' }}>
          🔎 Search Preview
        </h2>

        {/* View toggle */}
        <div className="flex items-center gap-1 p-1 rounded-xl" style={{ background: 'rgba(255,255,255,0.05)' }}>
          {[
            { id: 'desktop', Icon: Monitor },
            { id: 'mobile',  Icon: Smartphone },
          ].map(({ id, Icon }) => (
            <button
              key={id}
              id={`view-${id}`}
              onClick={() => setView(id)}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
              style={{
                background: view === id ? 'rgba(139,92,246,0.3)' : 'transparent',
                color: view === id ? '#c4b5fd' : '#64748b',
                border: view === id ? '1px solid rgba(139,92,246,0.4)' : '1px solid transparent',
              }}
            >
              <Icon size={13} />
              {id.charAt(0).toUpperCase() + id.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {/* Character count pills */}
      <div className="flex gap-3">
        <div className="flex items-center gap-2 text-xs">
          <span style={{ color: '#475569' }}>Title:</span>
          <span className="font-mono px-2 py-0.5 rounded"
                style={{ background: titleLen <= 60 ? 'rgba(16,185,129,0.1)' : 'rgba(244,63,94,0.1)',
                         color: titleLen <= 60 ? '#34d399' : '#fb7185' }}>
            {titleLen}/60
          </span>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <span style={{ color: '#475569' }}>Meta:</span>
          <span className="font-mono px-2 py-0.5 rounded"
                style={{ background: metaLen <= 160 ? 'rgba(16,185,129,0.1)' : 'rgba(244,63,94,0.1)',
                         color: metaLen <= 160 ? '#34d399' : '#fb7185' }}>
            {metaLen}/160
          </span>
        </div>
      </div>

      {/* Before / After previews */}
      <div className="space-y-6">
        <PreviewComponent title={original?.title} description={original?.description} url={url} label="Before — Original" />
        <div style={{ borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '24px' }}>
          <PreviewComponent title={optimized?.title} description={optimized?.description} url={url} label="After — AI Optimized ✨" />
        </div>
      </div>
    </div>
  )
}
