'use client'
import { useState } from 'react'

export default function Page() {
  const [clip, setClip] = useState(null)

  async function make(event) {
    event.preventDefault()
    const prompt = new FormData(event.currentTarget).get('prompt')
    const res = await fetch('/api/clips', { method: 'POST', body: JSON.stringify({ prompt }) })
    const { id, error } = await res.json()
    if (error) return setClip({ error })
    setClip({ status: 'queued' })
    for (;;) {
      await new Promise((r) => setTimeout(r, 5000))
      const next = await (await fetch(`/api/clips/${id}`)).json()
      setClip(next)
      if (next.error || !['queued', 'running'].includes(next.status)) return
    }
  }

  return (
    <form onSubmit={make}>
      <textarea name="prompt" required maxLength={2000} />
      <button>Make the clip</button>
      {clip?.url ? <video src={clip.url} controls /> : <p>{clip?.error ?? clip?.status}</p>}
    </form>
  )
}
