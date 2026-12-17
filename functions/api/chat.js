/* PDS Creative website chatbot: Cloudflare Pages Function at POST /api/chat.
   Needs one secret in Cloudflare (Pages project > Settings > Variables and secrets):
     ANTHROPIC_API_KEY   your Claude API key (type: Secret)
   Optional:
     CHAT_MODEL          defaults to claude-haiku-4-5
   The browser never sees the key. Replies stream back as plain text. */

import { KNOWLEDGE } from './_knowledge.js';

const MODEL = 'claude-haiku-4-5';
const MAX_TURNS = 16;          // messages kept from the conversation
const MAX_CHARS = 1200;        // per visitor message
const MAX_TOKENS = 450;        // per reply
const ALLOWED = [/^https:\/\/(www\.)?pdscreative\.(com|co\.uk)$/, /^https:\/\/[a-z0-9-]+\.pdscreative-website\.pages\.dev$/, /^https:\/\/pdscreative-website\.pages\.dev$/, /^http:\/\/localhost(:\d+)?$/];

const json = (obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });

export async function onRequestPost({ request, env }) {
  const origin = request.headers.get('origin') || '';
  if (origin && !ALLOWED.some(r => r.test(origin))) return json({ error: 'forbidden' }, 403);
  if (!env.ANTHROPIC_API_KEY) return json({ error: 'not_configured' }, 503);

  let body;
  try { body = await request.json(); } catch { return json({ error: 'bad_request' }, 400); }
  const raw = Array.isArray(body.messages) ? body.messages.slice(-MAX_TURNS) : [];
  const messages = raw
    .filter(m => m && (m.role === 'user' || m.role === 'assistant') && typeof m.content === 'string' && m.content.trim())
    .map(m => ({ role: m.role, content: m.content.slice(0, m.role === 'user' ? MAX_CHARS : 4000) }));
  while (messages.length && messages[0].role !== 'user') messages.shift();
  if (!messages.length || messages[messages.length - 1].role !== 'user') return json({ error: 'bad_request' }, 400);

  const page = typeof body.page === 'string' ? body.page.slice(0, 120) : '/';
  const upstream = await fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST',
    headers: { 'content-type': 'application/json', 'x-api-key': env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01' },
    body: JSON.stringify({
      model: env.CHAT_MODEL || MODEL,
      max_tokens: MAX_TOKENS,
      stream: true,
      system: [
        { type: 'text', text: KNOWLEDGE, cache_control: { type: 'ephemeral' } },
        { type: 'text', text: `The visitor is on the page ${page}. Today is ${new Date().toISOString().slice(0, 10)}.` }
      ],
      messages
    })
  });
  if (!upstream.ok || !upstream.body) return json({ error: 'upstream', status: upstream.status }, 502);

  // Turn Anthropic's event stream into plain text for the widget.
  const { readable, writable } = new TransformStream();
  (async () => {
    const writer = writable.getWriter(), enc = new TextEncoder(), dec = new TextDecoder();
    const reader = upstream.body.getReader();
    let buf = '';
    try {
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        let i;
        while ((i = buf.indexOf('\n')) >= 0) {
          const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
          if (!line.startsWith('data:')) continue;
          try {
            const ev = JSON.parse(line.slice(5));
            if (ev.type === 'content_block_delta' && ev.delta && ev.delta.type === 'text_delta') await writer.write(enc.encode(ev.delta.text));
          } catch { /* ignore keep-alives */ }
        }
      }
    } finally { await writer.close(); }
  })();
  return new Response(readable, { headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' } });
}

