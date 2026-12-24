// POST /api/clips {"prompt": "…"} → {"id": "vgen_…"}. The key stays on the server.
export async function POST(request) {
  const { prompt } = await request.json()
  if (typeof prompt !== 'string' || !prompt.trim() || prompt.length > 2000) {
    return Response.json({ error: 'Send a prompt of 1 to 2,000 characters.' }, { status: 400 })
  }
  const res = await fetch('https://loopling.ai/v1/video/generations', {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${process.env.LOOPLING_API_KEY}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      model: 'seedance-2.6-flash',
      prompt,
      aspect_ratio: '16:9',
      resolution: '720p',
      duration: 5,
    }),
  })
  const body = await res.json()
  if (res.status !== 202) return Response.json({ error: body.error.message }, { status: res.status })
  return Response.json({ id: body.id }, { status: 202 })
}
