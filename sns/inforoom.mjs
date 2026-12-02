/* 카톡 "국제학교 학부모 정보방"에 붙여 넣을 오늘의 정보 글 → 텔레그램 (2026-12-02)
   - 카톡 오픈채팅은 자동 글쓰기 API가 없고 봇 사용은 규정 위반이라, 글만 만들어 보내고 사용자가 붙여 넣는다.
   - 사이트 rss.xml 에서 아직 안 보낸 글 중 가장 최근 1편. 보낸 글 주소는 저장소 변수 ROOM_SENT_LOG 에 남긴다. */
import fs from 'node:fs';
import path from 'node:path';
const { TG_TOKEN, TG_CHAT, SENT_LOG = '' } = process.env;
if (!TG_TOKEN || !TG_CHAT) throw new Error('TG_TOKEN/TG_CHAT 이 없습니다');
const unx = s => s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const tag = (s, t) => { const m = s.match(new RegExp('<' + t + '>(?:<!\\[CDATA\\[)?([\\s\\S]*?)(?:\\]\\]>)?</' + t + '>')); return m ? unx(m[1].trim()) : ''; };
const xml = await (await fetch('https://internationalschool.kr/rss.xml')).text();
const items = [...xml.matchAll(/<item>([\s\S]*?)<\/item>/g)]
  .map(m => ({ title: tag(m[1], 'title'), link: tag(m[1], 'link'), desc: tag(m[1], 'description'), date: new Date(tag(m[1], 'pubDate')) }))
  .filter(i => i.link).sort((a, b) => b.date - a.date);
const sent = SENT_LOG.split('\n').filter(Boolean);
const next = items.find(i => !sent.includes(i.link));
if (!next) { console.log('보낼 글 없음'); process.exit(0); }
let heads = [];
try {
  const html = await (await fetch(next.link)).text();
  heads = [...html.matchAll(/<h2[^>]*>([^<]+)<\/h2>/g)].map(m => unx(m[1]).replace(/^\d+[.)]\s*/, '').trim())
    .filter(h => h && !/다른 글|관련 글|함께 읽|목차/.test(h)).slice(0, 4);
} catch (e) {}
const desc = next.desc.length > 140 ? next.desc.slice(0, 139) + '…' : next.desc;
const text = [`📌 오늘의 국제학교 정보`, '', next.title, '', desc, ...(heads.length ? ['', ...heads.map(h => '✔ ' + h)] : []), '',
  `👉 자세히 보기\n${next.link}?utm_source=kakao_room`, '', '우리 아이 경우가 궁금하면 여기 편하게 물어보세요 🙌'].join('\n');
const tg = async (t) => { const r = await (await fetch(`https://api.telegram.org/bot${TG_TOKEN}/sendMessage`, { method: 'POST', body: new URLSearchParams({ chat_id: TG_CHAT, text: t, disable_web_page_preview: 'true' }) })).json(); if (!r.ok) throw new Error(r.description); };
await tg('💬 오늘 카톡 "국제학교 학부모 정보방"에 올릴 글\n아래 메시지를 꾹 눌러 복사 → 정보방에 붙여넣기 (저녁 8~10시가 가장 많이 봐요)');
await tg(text);
console.log('보냄:', next.title);
if (process.env.RUNNER_TEMP) fs.writeFileSync(path.join(process.env.RUNNER_TEMP, 'sent_log'), [next.link, ...sent].slice(0, 60).join('\n'));
