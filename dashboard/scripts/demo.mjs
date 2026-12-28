// The production browser tests run the same loopback-only server as the
// portable demonstration. No npm modules or Python are needed here.
import { spawn } from 'node:child_process'
import { readFile } from 'node:fs/promises'
import { createServer } from 'node:http'
import { extname } from 'node:path'

const types = {
  '.js': 'text/javascript',
  '.css': 'text/css',
  '.woff2': 'font/woff2',
  '.svg': 'image/svg+xml',
  '.html': 'text/html',
}
export async function serve(root) {
  const server = createServer(async (request, reply) => {
    const name = request.url === '/' ? 'index.html' : request.url.slice(1)
    const mime = types[extname(name)]
    if (
      request.headers.host !== '127.0.0.1:' + server.address().port ||
      request.method !== 'GET' ||
      !mime ||
      !/^(index\.html|fortitude\.svg|assets\/[\w.-]+)$/.test(name)
    )
      return reply.writeHead(404).end()
    try {
      const content = await readFile(new URL(name, root))
      reply
        .writeHead(200, {
          'Content-Type': mime,
          'Cache-Control': 'no-store',
          'X-Content-Type-Options': 'nosniff',
          'Content-Security-Policy':
            "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'",
        })
        .end(content)
    } catch {
      reply.writeHead(404).end()
    }
  })
  await new Promise((resolve, reject) => server.once('error', reject).listen(0, '127.0.0.1', resolve))
  return { server, origin: 'http://127.0.0.1:' + server.address().port }
}

if (import.meta.main) {
  const { origin } = await serve(new URL('./', import.meta.url))
  const url = origin + '/#tour'
  console.log(
    'Fortitude | Offline rehearsal\nOpen ' + url + '\nKeep this window open. Press Ctrl+C to stop.',
  )
  if (process.platform === 'win32' && !process.argv.includes('--no-open')) {
    spawn('explorer.exe', [url], { windowsHide: true, stdio: 'ignore' }).on('error', () =>
      console.log('Paste the link into your browser.'),
    )
  }
}
