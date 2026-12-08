/* 카톡 "국제학교 학부모 정보방"에 붙여 넣을 오늘의 정보 글 → 텔레그램 (2026-12-02)
   - 카톡 오픈채팅은 자동 글쓰기 API가 없고 봇 사용은 규정 위반이라, 글만 만들어 보내고 사용자가 붙여 넣는다.
   - 사이트 rss.xml 에서 아직 안 보낸 글 중 가장 최근 1편. 보낸 글 주소는 저장소 변수 ROOM_SENT_LOG 에 남긴다. */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const { TG_TOKEN, TG_CHAT, SENT_LOG = '' } = process.env;
if (!TG_TOKEN || !TG_CHAT) throw new Error('TG_TOKEN/TG_CHAT 이 없습니다');
const unx = s => s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const tag = (s, t) => { const m = s.match(new RegExp('<' + t + '>(?:<!\\[CDATA\\[)?([\\s\\S]*?)(?:\\]\\]>)?</' + t + '>')); return m ? unx(m[1].trim()) : ''; };
const xml = await (await fetch('https://internationalschool.kr/rss.xml')).text();
const items = [...xml.matchAll(/<item>([\s\S]*?)<\/item>/g)]
  .map(m => ({ title: tag(m[1], 'title'), link: tag(m[1], 'link'), desc: tag(m[1], 'description'), date: new Date(tag(m[1], 'pubDate')) }))
  .filter(i => i.link).sort((a, b) => b.date - a.date);
const sent = SENT_LOG.split('\n').filter(Boolean);
/* 2026-12-08 사용자: "특정 한 학교가 아니라 국제학교에 관심 있는 모든 학부모가 볼 정보로" — 학교 이름이 든 글은 건너뛴다 */
const here = path.dirname(fileURLToPath(import.meta.url));
const nospace = s => s.replace(/[\s·]/g, '');
const schoolNames = (() => {
  const names = new Set();
  for (const f of ['intl-schools-data.js', 'special-schools.js']) {
    let t = '';
    try { t = fs.readFileSync(path.join(here, '..', '데이터', f), 'utf8'); } catch { continue; }
    for (const m of t.matchAll(/\b(?:n|sn|name):\s*["']([^"']+)["']/g)) { const v = nospace(m[1]); if (v.length >= 3) names.add(v); }
  }
  return [...names];
})();
const schoolOf = title => {
  const t = nospace(title);
  return schoolNames.find(n => t.includes(n)) || (title.match(/[가-힣A-Za-z]{2,}(국제고|국제중|외국인학교)/) || [])[0] || null;
};
const general = items.filter(i => { const s = schoolOf(i.title); if (s) console.log('학교 글이라 건너뜀:', s, '|', i.title); return !s; });
const next = general.find(i => !sent.includes(i.link));
if (!next) { console.log('보낼 글 없음'); process.exit(0); }
/* 2026-12-04 사용자: "진짜 유용한 정보 많이, 우리 아이 경우가 궁금하면 1:1 채팅으로" — 소제목마다 핵심 내용까지 넣는다 */
const strip = h => unx(h.replace(/<br\s*\/?>/g, ' ').replace(/<[^>]+>/g, '')).replace(/\s+/g, ' ').trim();
const cut = (t, n) => t.length > n ? t.slice(0, n - 1).replace(/\s+\S*$/, '') + '…' : t;
const firstSent = t => { const m = t.match(/^(.+?[.!?])(\s|$)/); return m ? m[1] : t; };
let secs = [];
try {
  const html = (await (await fetch(next.link)).text()).replace(/\n/g, ' ');
  const parts = html.split(/<h2[^>]*>/).slice(1);
  for (const part of parts) {
    const h = strip(part.split('</h2>')[0]).replace(/^\d+[.)]\s*/, '');
    if (!h || /다른 글|관련 글|함께 읽|목차|상담|신청/.test(h)) continue;
    const body = part.split('</h2>')[1].split(/<h2|<section|<\/article|<footer/)[0];
    let pts = [];
    const lis = [...body.matchAll(/<li[^>]*>([\s\S]*?)<\/li>/g)].map(m => strip(m[1])).filter(Boolean);
    const rows = [...body.matchAll(/<tr[^>]*>([\s\S]*?)<\/tr>/g)].map(m => [...m[1].matchAll(/<t[dh][^>]*>([\s\S]*?)<\/t[dh]>/g)].map(c => strip(c[1])))
      .filter(r => r.length && !/<th/.test(''));
    if (lis.length) pts = lis.slice(0, 3).map(t => cut(t, 80));
    else if (rows.length > 1) pts = rows.slice(1, 4).map(r => cut(r.filter(Boolean).join(' — '), 80));
    else { const ps = [...body.matchAll(/<p[^>]*>([\s\S]*?)<\/p>/g)].map(m => strip(m[1])).filter(t => t.length > 15); if (ps[0]) pts = [cut(firstSent(ps[0]), 95)]; }
    secs.push({ h, pts });
    if (secs.length >= 4) break;
  }
} catch (e) { console.log('본문 읽기 실패:', e.message); }
const KAKAO_1on1 = 'https://open.kakao.com/o/sgZovOVi';
const desc = next.desc.length > 140 ? next.desc.slice(0, 139) + '…' : next.desc;
const body = secs.length ? secs.flatMap((x, k) => ['', `${['①', '②', '③', '④'][k]} ${x.h}`, ...x.pts.map(t => '· ' + t)]) : [];
const text = [`📌 오늘의 국제학교 정보`, '', `[${next.title}]`, '', desc, ...body, '',
  `👉 전체 내용 보기\n${next.link}?utm_source=kakao_room`, '',
  '━━━━━━━━━━',
  '💬 우리 아이 경우가 궁금하시면',
  '학교·학년·고민을 1:1 채팅으로 편하게 보내 주세요. 아이 상황에 맞춰 답해 드려요.',
  `👉 1:1 채팅 ${KAKAO_1on1}`].join('\n');
const DRY = process.env.DRY === "1";
const tg = async (t) => { if (DRY) { console.log('----', t); return; } const r = await (await fetch(`https://api.telegram.org/bot${TG_TOKEN}/sendMessage`, { method: 'POST', body: new URLSearchParams({ chat_id: TG_CHAT, text: t, disable_web_page_preview: 'true' }) })).json(); if (!r.ok) throw new Error(r.description); };
await tg(`💬 카톡 "국제학교 학부모 정보방"에 올릴 오늘의 정보글 (오전)\n아래 메시지를 꾹 눌러 복사 → 정보방에 붙여넣기`);
await tg(text);
console.log('보냄:', next.title);
if (process.env.RUNNER_TEMP) fs.writeFileSync(path.join(process.env.RUNNER_TEMP, 'sent_log'), [next.link, ...sent].slice(0, 60).join('\n'));
