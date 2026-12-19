/* Keeps the repo's working files off the public site: the notes (.md files)
   and everything under /tools/ (generators, price sources, client tools). */
export async function onRequest(context) {
  const path = new URL(context.request.url).pathname.toLowerCase();
  if (path.startsWith('/tools/') || path === '/tools' || path.endsWith('.md') || path === '/readme' || path === '/claude' || path === '/designer-prompt') {
    return new Response('Not found', { status: 404, headers: { 'content-type': 'text/plain', 'x-robots-tag': 'noindex' } });
  }
  return context.next();
}
