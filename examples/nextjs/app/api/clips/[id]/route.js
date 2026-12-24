// GET /api/clips/vgen_… → {"status", "url"?, "error"?}
export async function GET(_request, { params }) {
  const { id } = await params
  const res = await fetch(`https://loopling.ai/v1/video/generations/${encodeURIComponent(id)}`, {
    headers: { Authorization: `Bearer ${process.env.LOOPLING_API_KEY}` },
    cache: 'no-store',
  })
  const body = await res.json()
  if (!res.ok) return Response.json({ error: body.error.message }, { status: res.status })
  return Response.json({ status: body.status, url: body.video?.url, error: body.error?.message })
}
