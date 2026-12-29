/* Tells Bing, DuckDuckGo's supplier and other IndexNow engines which pages are new. Google does not take part.
 * The key is public by design: it only proves that whoever sends the list can also put a file on the site.
 *   node scripts/tell_search_engines.mjs            pages whose sitemap date is within the last 8 days
 *   node scripts/tell_search_engines.mjs --all      every page (use once, after the first go-live)
 *   add --dry to print the count and send nothing */
import fs from 'node:fs';

const HOST = 'www.spraymapca.org';
const KEY = '5aa721aeab4447cca829a1930ce9b2d9';
const args = process.argv.slice(2);
const since = new Date(Date.now() - 8 * 864e5).toISOString().slice(0, 10);
const xml = fs.readFileSync(new URL('../sitemap.xml', import.meta.url), 'utf8');
const urls = [...xml.matchAll(/<loc>([^<]+)<\/loc>(?:<lastmod>([^<]+)<\/lastmod>)?/g)]
  .filter((m) => args.includes('--all') || (m[2] && m[2] >= since)).map((m) => m[1]);
console.log(urls.length + ' pages to report');
if (urls.length && !args.includes('--dry')) {
  const live = await fetch('https://' + HOST + '/' + KEY + '.txt');
  if (!live.ok || (await live.text()).trim() !== KEY) throw new Error('The key file is not live yet, so nothing was sent.');
  const r = await fetch('https://api.indexnow.org/indexnow', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
    body: JSON.stringify({ host: HOST, key: KEY, urlList: urls }),
  });
  console.log('Answer: ' + r.status);
  if (r.status >= 400) process.exitCode = 1;
}
