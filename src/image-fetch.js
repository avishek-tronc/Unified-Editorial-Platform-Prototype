'use strict';

/**
 * Fetches a public web image on behalf of the reviewer's Outline Tool, so images pasted from
 * other sites (journal pages block cross-site reads) can be stored inside the note and drawn
 * into the PDF export. Guarded against misuse: http(s) only, public addresses only (no
 * localhost / private / link-local ranges, checked again after every redirect), image
 * content types only, size and time limits.
 */
const dns = require('dns').promises;
const net = require('net');

const MAX_BYTES = 8 * 1024 * 1024;
const TIMEOUT_MS = 10000;
const MAX_REDIRECTS = 3;

function privateIp(ip) {
  if (net.isIPv4(ip)) {
    const [a, b] = ip.split('.').map(Number);
    return a === 0 || a === 10 || a === 127 || (a === 100 && b >= 64 && b <= 127) || (a === 169 && b === 254) ||
      (a === 172 && b >= 16 && b <= 31) || (a === 192 && b === 168) || (a === 198 && (b === 18 || b === 19)) || a >= 224;
  }
  const v = ip.toLowerCase();
  if (v.startsWith('::ffff:')) return privateIp(v.slice(7));
  return v === '::' || v === '::1' || v.startsWith('fc') || v.startsWith('fd') || v.startsWith('fe8') || v.startsWith('fe9') || v.startsWith('fea') || v.startsWith('feb') || v.startsWith('ff');
}

async function assertPublic(url) {
  if (!/^https?:$/.test(url.protocol)) throw Object.assign(new Error('Only http and https images can be fetched.'), { status: 400 });
  if (url.username || url.password) throw Object.assign(new Error('Unsupported image address.'), { status: 400 });
  const host = url.hostname.replace(/^\[|\]$/g, '');
  const addrs = net.isIP(host) ? [host] : (await dns.lookup(host, { all: true })).map(a => a.address);
  if (!addrs.length || addrs.some(privateIp)) throw Object.assign(new Error('That image address is not allowed.'), { status: 400 });
}

async function fetchImage(raw) {
  let url;
  try { url = new URL(String(raw || '')); } catch { throw Object.assign(new Error('Invalid image address.'), { status: 400 }); }
  for (let hop = 0; hop <= MAX_REDIRECTS; hop++) {
    await assertPublic(url);
    const ctl = new AbortController();
    const timer = setTimeout(() => ctl.abort(), TIMEOUT_MS);
    let res;
    try {
      res = await fetch(url, { redirect: 'manual', signal: ctl.signal, headers: { accept: 'image/avif,image/webp,image/png,image/svg+xml,image/*;q=0.8', 'user-agent': 'Mozilla/5.0 (UEP prototype image fetch)' } });
    } catch (e) {
      clearTimeout(timer);
      throw Object.assign(new Error('The image could not be downloaded.'), { status: 502 });
    }
    if (res.status >= 300 && res.status < 400 && res.headers.get('location')) {
      clearTimeout(timer);
      url = new URL(res.headers.get('location'), url);
      continue;
    }
    try {
      if (!res.ok) throw Object.assign(new Error(`The image site answered ${res.status}.`), { status: 502 });
      const type = (res.headers.get('content-type') || '').split(';')[0].trim().toLowerCase();
      if (!/^image\/(png|jpe?g|gif|webp|svg\+xml|avif|bmp)$/.test(type)) throw Object.assign(new Error('That address is not an image.'), { status: 415 });
      const len = Number(res.headers.get('content-length') || 0);
      if (len > MAX_BYTES) throw Object.assign(new Error('The image is too large (over 8 MB).'), { status: 413 });
      const chunks = []; let size = 0;
      for await (const chunk of res.body) {
        size += chunk.length;
        if (size > MAX_BYTES) { ctl.abort(); throw Object.assign(new Error('The image is too large (over 8 MB).'), { status: 413 }); }
        chunks.push(chunk);
      }
      return { type, buffer: Buffer.concat(chunks) };
    } finally { clearTimeout(timer); }
  }
  throw Object.assign(new Error('Too many redirects.'), { status: 502 });
}

module.exports = { fetchImage, privateIp };
