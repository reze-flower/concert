#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the live-concert companion site (single self-contained index.html).

Usage:  python build.py
Output: ./index.html
"""
from __future__ import annotations

import json
from pathlib import Path

from content import META, PIECES

HERE = Path(__file__).resolve().parent
OUT = HERE / "index.html"

DATA = {"meta": META, "pieces": PIECES}
DATA_JSON = json.dumps(DATA, ensure_ascii=False, separators=(",", ":"))
assert "</" not in DATA_JSON, "data must not contain a closing script tag"


PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#0b0907">
<title>现场伴听 · 维也纳皇家交响乐团 2027 新年音乐会</title>
<style>
:root{
  --bg:#0b0907; --bg2:#14100c; --card:#17130e;
  --ink:#f2ead9; --soft:#d6ccb8; --muted:#9c907d; --faint:#6f6657;
  --gold:#c9a56a; --gold2:#e9d3a4; --ember:#7a4a22; --velvet:#3a1014;
  --line:rgba(201,165,106,.26); --line2:rgba(201,165,106,.13);
  --panel:rgba(255,255,255,.028);
  --serif:"Songti SC","Noto Serif SC","Source Han Serif SC","STSong","SimSun",Georgia,"Times New Roman",serif;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
  --mono:"SFMono-Regular","JetBrains Mono",Consolas,"Liberation Mono",monospace;
  --ease:cubic-bezier(.16,.8,.2,1);
}
html.dark{
  --bg:#040404; --bg2:#070605; --card:#0a0908;
  --ink:#b7ae9d; --soft:#8d8577; --muted:#686156; --faint:#4d483f;
  --gold:#8a7245; --gold2:#9c8658; --ember:#3a2412; --velvet:#1c080a;
  --line:rgba(138,114,69,.26); --line2:rgba(138,114,69,.12);
  --panel:rgba(255,255,255,.018);
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0;color:var(--ink);font-family:var(--sans);line-height:1.7;
  background:linear-gradient(180deg,var(--bg),var(--bg2));
  -webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;
  min-height:100vh;overflow-x:hidden;
}

/* ---------- atmosphere: velvet, candlelight, grain, frame ---------- */
.velvet{
  position:fixed;inset:0;z-index:0;pointer-events:none;
  background:
    repeating-linear-gradient(118deg, rgba(255,236,200,.020) 0 1px, transparent 1px 8px),
    repeating-linear-gradient(62deg, rgba(0,0,0,.20) 0 2px, transparent 2px 12px),
    linear-gradient(118deg, rgba(255,236,200,.055), transparent 36%, rgba(0,0,0,.30) 62%, rgba(255,236,200,.035) 100%);
}
.glow{
  position:fixed;inset:0;pointer-events:none;z-index:0;
  background:
    radial-gradient(44% 30% at 50% -4%, rgba(233,211,164,.17), transparent 70%),
    radial-gradient(62% 42% at 86% -8%, rgba(201,165,106,.15), transparent 62%),
    radial-gradient(52% 36% at 4% 16%, rgba(122,74,34,.16), transparent 60%);
  animation:flicker 9s ease-in-out infinite alternate;
}
@keyframes flicker{0%{opacity:.78}45%{opacity:1}100%{opacity:.86}}
body::after{
  content:"";position:fixed;inset:0;pointer-events:none;z-index:1;opacity:.04;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2'/%3E%3C/filter%3E%3Crect width='180' height='180' filter='url(%23n)'/%3E%3C/svg%3E");
}
html.dark body::after{opacity:.015}
html.dark .glow{opacity:.22;animation:none}
html.dark .velvet{opacity:.5}

.backdrop{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden}
.backdrop::after{
  content:"";position:absolute;inset:0;
  background:radial-gradient(125% 88% at 50% 36%, transparent 28%, rgba(4,3,2,.74) 100%);
}
.motif{position:absolute;inset:0;width:100%;height:100%;color:var(--gold);opacity:.46;transition:opacity .5s ease}
.motif *{fill:none;stroke:currentColor;stroke-width:.7;vector-effect:non-scaling-stroke}
.motif .f{fill:currentColor;stroke:none;opacity:.55}
.motif .v{fill:var(--velvet);stroke:none;opacity:.62}
html.dark .motif{opacity:.2}

.frame{position:fixed;inset:8px;z-index:2;pointer-events:none;border:1px solid var(--line2)}
.frame::before{content:"";position:absolute;inset:5px;border:1px solid rgba(201,165,106,.07)}
html.at-cover .frame{border-color:var(--line)}

.veil{
  position:fixed;inset:0;z-index:80;pointer-events:none;opacity:0;
  background:radial-gradient(70% 60% at 50% 50%, rgba(26,17,9,.5), rgba(4,3,2,.95));
}
.veil.on{animation:veil .84s ease both}
@keyframes veil{0%{opacity:0}38%{opacity:1}100%{opacity:0}}
@media (prefers-reduced-motion: reduce){
  .glow,.veil.on{animation:none}
  *{animation-duration:.01ms!important;transition-duration:.01ms!important}
}
a{color:var(--gold2)}
button{font:inherit}

/* ---------- chrome ---------- */
.bar{
  position:sticky;top:0;z-index:70;
  display:flex;align-items:center;justify-content:space-between;gap:10px;
  padding:11px 18px;
  background:rgba(11,9,7,.78);
  -webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);
  border-bottom:1px solid var(--line2);
}
html.dark .bar{background:rgba(4,4,4,.9)}
.brand{font-family:var(--serif);font-size:.7rem;letter-spacing:.3em;color:var(--gold);white-space:nowrap}
.where{font-family:var(--serif);font-size:.7rem;letter-spacing:.14em;color:var(--muted);white-space:nowrap}
html.at-cover .where,html.at-cover #btn-deep{display:none}
.bar-btns{display:flex;gap:6px;flex:none}
.bar-btns button{
  font-family:var(--serif);font-size:.72rem;letter-spacing:.1em;padding:5px 11px;border-radius:2px;cursor:pointer;
  border:1px solid var(--line2);background:transparent;color:var(--muted);
  transition:color .2s ease,background .2s ease,border-color .2s ease;
}
.bar-btns button:hover{color:var(--ink);border-color:var(--line)}
.bar-btns button[aria-pressed="true"]{color:#17110a;background:var(--gold);border-color:var(--gold)}
.bar-btns button:focus-visible,.nav button:focus-visible,.btn:focus-visible,select:focus-visible,textarea:focus-visible,input:focus-visible{outline:2px solid var(--gold2);outline-offset:2px}
.rail{position:sticky;top:43px;z-index:69;height:2px;background:rgba(255,255,255,.04)}
.rail span{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--ember),var(--gold2));transition:width .5s var(--ease)}
.sweep{
  position:fixed;top:45px;left:0;right:0;height:1px;z-index:71;pointer-events:none;opacity:0;
  background:linear-gradient(90deg,transparent,var(--gold2),transparent);transform:scaleX(0);
}
.sweep.on{animation:sweep .8s ease both}
@keyframes sweep{0%{transform:scaleX(0);opacity:0}30%{opacity:.95}100%{transform:scaleX(1);opacity:0}}

main{position:relative;z-index:3;max-width:660px;margin:0 auto;padding:26px 22px 140px}
html.at-cover main{padding-bottom:56px}
.stage{transition:opacity .36s ease,transform .36s var(--ease),filter .36s ease}
.stage.leaving{opacity:0;transform:translateY(-14px);filter:blur(3px)}
.stage.entering>*{animation:rise .62s var(--ease) both;animation-delay:calc(var(--d,0)*65ms + 70ms)}
@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}

/* ---------- shared type ---------- */
.eyebrow{margin:0 0 16px;font-family:var(--serif);font-size:.7rem;letter-spacing:.34em;color:var(--gold);text-transform:uppercase}
.rule{width:120px;height:1px;margin:24px auto 20px;background:linear-gradient(90deg,transparent,var(--gold),transparent)}
.btn{
  display:block;width:100%;min-height:56px;border-radius:2px;cursor:pointer;letter-spacing:.16em;font-size:1rem;
  font-family:var(--serif);
  transition:transform .16s ease,opacity .2s ease,border-color .2s ease,color .2s ease;
}
.btn.primary{background:linear-gradient(180deg,var(--gold2),var(--gold));color:#17110a;border:1px solid var(--gold2);font-weight:600}
.btn.quiet{background:transparent;color:var(--muted);border:1px solid var(--line2);min-height:48px;font-size:.88rem;letter-spacing:.2em}
.btn.quiet:hover{color:var(--ink);border-color:var(--line)}
.btn:active{transform:scale(.99)}
.fine{margin:22px 0 0;font-size:.76rem;line-height:1.9;color:var(--faint)}
.credits-line{margin:18px 0 0;font-family:var(--serif);font-size:.78rem;letter-spacing:.08em;color:var(--muted);line-height:1.9}
.credits-line b{color:var(--gold);font-weight:600;margin-right:6px}

/* ---------- cover: a poster ---------- */
.cover{
  min-height:calc(100vh - 96px);
  display:flex;flex-direction:column;justify-content:center;align-items:center;
  text-align:center;padding:18px 4px 34px;
}
.crest{width:72px;height:72px;margin:0 0 24px;color:var(--gold)}
.crest svg{width:100%;height:100%;fill:none;stroke:currentColor;stroke-width:1.1}
.crest svg .f{fill:currentColor;stroke:none}
.cover h1{
  margin:0;font-family:var(--serif);font-weight:800;line-height:1.22;letter-spacing:.08em;
  font-size:clamp(1.95rem,8vw,3.3rem);color:#fbf5e7;
}
.cover h1:focus{outline:none}
html.dark .cover h1{color:var(--ink)}
.cover .event{margin:16px 0 0;font-family:var(--serif);font-size:clamp(1.4rem,5.8vw,2.2rem);line-height:1.3;letter-spacing:.14em;color:var(--gold2)}
.cover .meta-line{margin:0 0 34px;font-family:var(--serif);font-size:.8rem;letter-spacing:.22em;color:var(--muted);line-height:2}
.cover-actions{display:grid;gap:12px;width:100%;max-width:340px;margin:0 auto}

/* ---------- piece: a programme page ---------- */
.kicker{display:flex;align-items:center;gap:12px;margin:0 0 16px;font-family:var(--serif);font-size:.74rem;letter-spacing:.24em;color:var(--gold)}
.kicker .sep{flex:1;height:1px;background:linear-gradient(90deg,var(--line),transparent)}
.kicker .dur{letter-spacing:.08em;color:var(--muted);white-space:nowrap}
.numeral{
  font-family:var(--serif);font-weight:700;line-height:.9;letter-spacing:.04em;
  font-size:clamp(3rem,14vw,5.2rem);color:transparent;
  -webkit-text-stroke:1px rgba(201,165,106,.6);margin:0 0 10px;
}
.title{margin:0 0 10px;font-family:var(--serif);font-weight:700;letter-spacing:.03em;line-height:1.3;font-size:clamp(1.9rem,7.4vw,3rem);color:#fbf5e7}
html.dark .title{color:var(--ink)}
.title:focus{outline:none}
.who{margin:0;font-family:var(--serif);font-size:.86rem;letter-spacing:.06em;color:var(--gold);line-height:1.75}
.primer{
  margin:18px 0 0;padding:12px 14px;border-left:2px solid var(--line);
  background:linear-gradient(90deg,rgba(201,165,106,.07),transparent);
  font-size:.9rem;line-height:1.85;color:var(--soft);
}
.primer span{display:block;margin-bottom:5px;font-family:var(--serif);font-size:.68rem;letter-spacing:.24em;color:var(--gold)}

.now{position:relative;margin:26px 0 26px;padding:2px 0 2px 20px;border-left:2px solid var(--gold)}
.now::before{content:"";position:absolute;left:-5px;top:6px;width:8px;height:8px;background:var(--bg);border:1px solid var(--gold);transform:rotate(45deg)}
.now h2{margin:0 0 10px;font-family:var(--serif);font-size:.7rem;font-weight:600;letter-spacing:.32em;color:var(--gold)}
.now p{margin:0;font-family:var(--serif);font-size:1.22rem;line-height:1.9;color:#fbf5e7}
html.dark .now p{color:var(--ink)}

.points{list-style:none;margin:0 0 28px;padding:0 0 0 22px;border-left:1px solid var(--line2)}
.points li{position:relative;padding:0 0 15px;font-size:.95rem;line-height:1.85;color:var(--soft)}
.points li:last-child{padding-bottom:0}
.points li::before{content:"";position:absolute;left:-27px;top:.62em;width:7px;height:7px;background:var(--bg);border:1px solid var(--gold);transform:rotate(45deg)}
.points b{display:block;font-family:var(--serif);font-weight:600;color:var(--gold2);font-size:.98rem;letter-spacing:.04em;margin-bottom:2px}

.quote{position:relative;margin:0 0 30px;padding:24px 8px;text-align:center}
.quote::before,.quote::after{content:"";display:block;height:1px;background:linear-gradient(90deg,transparent,var(--line),transparent)}
.quote::before{margin-bottom:20px}
.quote::after{margin-top:20px}
.quote .orn{display:block;margin:0 auto 12px;width:9px;height:9px;border:1px solid var(--gold);transform:rotate(45deg)}
.quote p{margin:0;font-family:var(--serif);font-size:1.1rem;line-height:1.95;color:var(--gold2);letter-spacing:.04em}

.more{border-top:1px solid var(--line2)}
.more:last-of-type{border-bottom:1px solid var(--line2)}
.more>summary{
  list-style:none;cursor:pointer;padding:16px 2px;display:flex;align-items:center;justify-content:space-between;gap:12px;
  font-family:var(--serif);font-size:.86rem;letter-spacing:.18em;color:var(--gold);
  -webkit-user-select:none;user-select:none;
}
.more>summary::-webkit-details-marker{display:none}
.more>summary span small{display:block;margin-top:3px;font-family:var(--mono);font-size:.58rem;letter-spacing:.26em;color:var(--faint)}
.more>summary::after{
  content:"";flex:none;width:8px;height:8px;border-right:1px solid var(--gold);border-bottom:1px solid var(--gold);
  transform:rotate(45deg);transition:transform .28s var(--ease);opacity:.85;
}
.more[open]>summary::after{transform:rotate(-135deg)}
.more-body{padding:0 2px 24px}
.more-body p{margin:0 0 10px;font-size:.93rem;line-height:1.95;color:var(--soft)}
.more-body p:last-child{margin-bottom:0}

.tl{display:flex;gap:0;overflow-x:auto;scroll-snap-type:x mandatory;padding:8px 2px 16px;-webkit-overflow-scrolling:touch}
.tl::-webkit-scrollbar{height:3px}
.tl::-webkit-scrollbar-thumb{background:var(--line);border-radius:3px}
.tl-node{
  position:relative;flex:0 0 68%;max-width:260px;scroll-snap-align:start;
  padding:16px 18px 4px 0;border-top:1px solid var(--line2);
}
.tl-node::before{content:"";position:absolute;left:0;top:-4px;width:7px;height:7px;background:var(--bg);border:1px solid var(--gold);transform:rotate(45deg)}
.tl-node.hot{border-top-color:var(--gold)}
.tl-node.hot::before{background:var(--gold)}
.tl-node h3{margin:0 0 6px;font-family:var(--serif);font-size:1.02rem;color:var(--gold2);letter-spacing:.03em}
.tl-node p{margin:0;font-size:.84rem;line-height:1.8;color:var(--soft)}

.lyric{padding:16px 18px;border-left:2px solid var(--line);background:linear-gradient(90deg,rgba(201,165,106,.06),transparent)}
.lyric .orig{margin:0 0 8px;font-family:var(--serif);font-style:italic;font-size:1rem;line-height:1.8;color:var(--gold2)}
.lyric .zh{margin:0 0 10px;font-family:var(--serif);font-size:1rem;line-height:1.85;color:#fbf5e7}
html.dark .lyric .zh{color:var(--ink)}
.lyric .note{margin:0;font-size:.84rem;line-height:1.8;color:var(--muted)}
.search{
  display:inline-block;margin-top:24px;font-family:var(--serif);font-size:.8rem;letter-spacing:.08em;color:var(--gold2);
  text-decoration:none;border-bottom:1px solid rgba(201,165,106,.4);padding-bottom:2px;
}
.search:hover{color:#fff;border-bottom-style:solid}

/* ---------- nav ---------- */
.nav{
  position:fixed;left:0;right:0;bottom:0;z-index:60;display:flex;gap:10px;
  padding:14px 18px calc(14px + env(safe-area-inset-bottom));
  background:linear-gradient(180deg,rgba(11,9,7,0),rgba(11,9,7,.94) 46%);
  -webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);
}
html.dark .nav{background:linear-gradient(180deg,rgba(4,4,4,0),rgba(4,4,4,.96) 46%)}
html.at-cover .nav{display:none}
.nav button{
  min-height:54px;border-radius:2px;cursor:pointer;letter-spacing:.14em;font-size:.95rem;font-family:var(--serif);
  transition:transform .16s ease,background .2s ease,border-color .2s ease,opacity .2s ease;
}
.nav button:active{transform:scale(.985)}
.nav .ghost{flex:1;background:rgba(255,255,255,.03);color:var(--soft);border:1px solid var(--line)}
.nav .ghost:hover{border-color:var(--gold);color:var(--ink)}
.nav .primary{flex:1.7;background:linear-gradient(180deg,var(--gold2),var(--gold));color:#17110a;border:1px solid var(--gold2);font-weight:600}
.nav .primary small{display:block;margin-top:2px;font-size:.7rem;font-weight:500;letter-spacing:.04em;opacity:.8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.nav button[disabled]{opacity:.35;cursor:default}

/* ---------- intermission ---------- */
.inter .title,.finale .title{margin:0 0 12px}
.clock{
  margin:18px 0 16px;padding:26px 18px;text-align:center;
  background:linear-gradient(135deg,rgba(201,165,106,.10),rgba(201,165,106,.02));border:1px solid var(--line);
}
.clock .time{font-family:var(--serif);font-size:clamp(2.6rem,13vw,4.2rem);letter-spacing:.08em;color:var(--gold2);line-height:1.1}
.clock .state{margin-top:8px;font-family:var(--serif);font-size:.82rem;color:var(--muted);letter-spacing:.14em}
.clock.done .time{animation:pulse 1.6s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.45}}
.clock-actions{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}
.clock-actions button,.presets button{
  flex:1 1 auto;min-height:44px;padding:0 12px;border-radius:2px;cursor:pointer;font-size:.86rem;letter-spacing:.08em;
  font-family:var(--serif);background:rgba(255,255,255,.03);color:var(--soft);border:1px solid var(--line2);
}
.clock-actions button:hover,.presets button:hover{border-color:var(--gold);color:var(--ink)}
.clock-actions .go{background:linear-gradient(180deg,var(--gold2),var(--gold));color:#17110a;border-color:var(--gold2);font-weight:600}
.presets{display:flex;gap:8px;margin:0 0 26px}
.sub{margin:26px 0 12px;font-family:var(--serif);font-size:.72rem;letter-spacing:.3em;color:var(--gold)}
.preview{list-style:none;margin:0;padding:0}
.preview li{display:flex;gap:12px;align-items:baseline;padding:12px 2px;border-bottom:1px solid var(--line2)}
.preview .n{font-family:var(--serif);font-size:.78rem;color:var(--gold);flex:none;width:26px}
.preview .t{font-family:var(--serif);font-size:1rem;color:var(--ink)}
.preview .d{margin-left:auto;font-size:.74rem;color:var(--muted);white-space:nowrap}

/* ---------- finale ---------- */
.field{margin:0 0 22px}
.field>label,.field>.label{display:block;margin-bottom:8px;font-family:var(--serif);font-size:.7rem;letter-spacing:.26em;color:var(--gold)}
select,textarea,input[type=text]{
  width:100%;padding:12px 14px;border-radius:2px;border:1px solid var(--line2);background:rgba(255,255,255,.03);
  color:var(--ink);font-family:var(--sans);font-size:.95rem;line-height:1.7;
}
textarea{resize:vertical;min-height:84px}
select{appearance:none;-webkit-appearance:none;background-image:linear-gradient(45deg,transparent 50%,var(--gold) 50%),linear-gradient(135deg,var(--gold) 50%,transparent 50%);background-position:calc(100% - 20px) 55%,calc(100% - 14px) 55%;background-size:6px 6px,6px 6px;background-repeat:no-repeat;padding-right:38px}
select option{background:#14100c;color:#f2ead9}
.encore-add{display:grid;grid-template-columns:1fr 1fr auto;gap:8px}
.encore-add button{min-height:44px;padding:0 14px;border-radius:2px;cursor:pointer;font-size:.86rem;font-family:var(--serif);background:rgba(255,255,255,.03);color:var(--soft);border:1px solid var(--line2)}
.encore-add button:hover{border-color:var(--gold);color:var(--ink)}
.enc{list-style:none;margin:12px 0 0;padding:0}
.enc li{display:flex;gap:10px;align-items:baseline;padding:10px 2px;border-bottom:1px solid var(--line2);font-size:.88rem}
.enc li b{font-family:var(--serif);color:var(--gold2);font-weight:600}
.enc li span{color:var(--soft);flex:1}
.enc li button{flex:none;background:transparent;border:0;color:var(--faint);cursor:pointer;font-size:.8rem;padding:2px 6px}
.enc li button:hover{color:var(--gold)}
.gen{display:grid;gap:10px;margin:26px 0 0}
.out{margin-top:20px}
.out img{display:block;width:100%;border:1px solid var(--line)}
.out .row{display:flex;gap:10px;margin-top:10px}
.out .row a,.out .row button{flex:1;text-align:center;min-height:44px;line-height:44px;border-radius:2px;font-size:.86rem;text-decoration:none;cursor:pointer;border:1px solid var(--line);background:rgba(255,255,255,.03);color:var(--gold2)}
.out pre{margin:12px 0 0;padding:14px;border:1px solid var(--line2);background:var(--panel);white-space:pre-wrap;word-break:break-word;font-family:var(--sans);font-size:.85rem;line-height:1.85;color:var(--soft)}
.out .tip{margin:10px 0 0;font-size:.8rem;color:var(--muted)}

/* ---------- drawer ---------- */
.drawer{position:fixed;inset:0;z-index:90;display:none;background:rgba(6,5,4,.95);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);overflow-y:auto;padding:20px 18px 40px}
.drawer.open{display:block}
.drawer-inner{max-width:660px;margin:0 auto}
.drawer-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:10px}
.drawer-head h2{margin:0;font-family:var(--serif);font-size:.78rem;letter-spacing:.3em;color:var(--gold);font-weight:600}
.drawer-head button{background:transparent;border:1px solid var(--line2);color:var(--muted);border-radius:2px;padding:5px 12px;font-size:.74rem;font-family:var(--serif);cursor:pointer}
.drawer-head button:hover{color:var(--ink);border-color:var(--line)}
.dcredits{margin:0 0 16px;font-family:var(--serif);font-size:.74rem;letter-spacing:.08em;color:var(--muted);line-height:1.9}
.dcredits b{color:var(--gold);font-weight:600;margin-right:5px}
.dlist{list-style:none;margin:0;padding:0}
.dlist li button{
  width:100%;display:flex;gap:12px;align-items:baseline;text-align:left;cursor:pointer;
  padding:13px 4px;border:0;border-bottom:1px solid var(--line2);background:transparent;color:var(--ink);
}
.dlist li button:hover{background:rgba(201,165,106,.06)}
.dlist .n{font-family:var(--serif);font-size:.78rem;color:var(--gold);flex:none;width:28px}
.dlist .t{font-family:var(--serif);font-size:1.02rem;line-height:1.5}
.dlist .m{margin-left:auto;flex:none;font-size:.72rem;color:var(--muted);white-space:nowrap}
.dlist .cur .t{color:var(--gold2)}
.dlist .done .m{color:var(--gold)}
.drawer-foot{margin-top:20px;display:flex;gap:10px}
.drawer-foot button{flex:1;min-height:44px;border-radius:2px;cursor:pointer;font-size:.84rem;font-family:var(--serif);background:rgba(255,255,255,.03);color:var(--soft);border:1px solid var(--line2)}
.drawer-foot button:hover{border-color:var(--gold);color:var(--ink)}
.dlist .grp{padding:16px 4px 6px;font-family:var(--serif);font-size:.68rem;letter-spacing:.28em;color:var(--faint);border-bottom:0}

@media (max-width:420px){
  .encore-add{grid-template-columns:1fr}
  .bar{padding:11px 14px}
  .brand{letter-spacing:.22em}
  main{padding:22px 18px 132px}
  html.at-cover main{padding-bottom:48px}
  .where{display:none}
}
@media (min-width:760px){
  main{padding:40px 24px 150px}
  .tl-node{flex-basis:230px}
}
@media print{
  .bar,.rail,.nav,.drawer,.glow,.velvet,.backdrop,.frame,.veil,.sweep{display:none!important}
  body{background:#fff;color:#111}
  .title,.cover h1,.now p,.quote p,.lyric .zh{color:#111!important}
  .more-body{color:#222}
}
</style>
</head>
<body>
<div class="velvet" aria-hidden="true"></div>
<div class="glow" aria-hidden="true"></div>
<div class="backdrop" id="backdrop" aria-hidden="true"></div>
<div class="frame" aria-hidden="true"></div>
<div class="veil" id="veil" aria-hidden="true"></div>
<div class="sweep" id="sweep" aria-hidden="true"></div>

<header class="bar">
  <span class="brand">现场伴听</span>
  <span class="where" id="where">开场</span>
  <div class="bar-btns">
    <button type="button" id="btn-dark" aria-pressed="false" title="暗场里更护眼">超暗</button>
    <button type="button" id="btn-deep" aria-pressed="false" title="展开全部长文">细读</button>
    <button type="button" id="btn-menu">节目单</button>
  </div>
</header>
<div class="rail" aria-hidden="true"><span id="rail-fill"></span></div>

<main>
  <div class="stage" id="stage" aria-live="polite"></div>
</main>

<nav class="nav" id="nav">
  <button type="button" class="ghost" id="btn-prev">上一首</button>
  <button type="button" class="primary" id="btn-next">下一首</button>
</nav>

<aside class="drawer" id="drawer" aria-label="节目单">
  <div class="drawer-inner">
    <div class="drawer-head">
      <h2>节目单 · 十三首</h2>
      <button type="button" id="drawer-close">关闭</button>
    </div>
    <p class="dcredits" id="dcredits"></p>
    <ul class="dlist" id="dlist"></ul>
    <div class="drawer-foot">
      <button type="button" id="drawer-reset">清空进度</button>
    </div>
  </div>
</aside>

<script id="data" type="application/json">__DATA__</script>
<script>
(function () {
  "use strict";
  var DATA = JSON.parse(document.getElementById("data").textContent);
  var P = DATA.pieces, M = DATA.meta;
  var KEY = "concert:2026-12-29:v1";
  var COVER = 0, INTER = 7, FINALE = 15, LAST = 15;

  var S = { pos: 0, done: {}, dark: false, deep: false, fav: "", memo: "", enc: [], clock: { dur: 1200, endsAt: 0, paused: false } };
  try { var raw = JSON.parse(localStorage.getItem(KEY) || "null"); if (raw && typeof raw === "object") {
    for (var k in raw) { if (Object.prototype.hasOwnProperty.call(raw, k)) S[k] = raw[k]; }
  } } catch (e) {}
  if (typeof S.pos !== "number" || S.pos < 0 || S.pos > LAST) S.pos = 0;
  if (!S.clock || typeof S.clock.dur !== "number") S.clock = { dur: 1200, endsAt: 0, paused: false };
  if (!Array.isArray(S.enc)) S.enc = [];

  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {}
  }
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function pieceAt(pos) {
    if (pos >= 1 && pos <= 6) return P[pos - 1];
    if (pos >= 8 && pos <= 14) return P[pos - 2];
    return null;
  }
  function posOf(num) { return num <= 6 ? num : num + 1; }
  function partLabel(part) { return part === 1 ? "上半场 · 第一部分" : "下半场 · 第二部分"; }
  function doneCount() { var n = 0; for (var i = 0; i < P.length; i++) if (S.done[P[i].num]) n++; return n; }
  function searchURL(q) { return "https://music.163.com/#/search/m/?s=" + encodeURIComponent(q) + "&type=1"; }
  function creditsHTML(sep) {
    return M.credits.map(function (c) { return "<b>" + esc(c[0]) + "</b>" + esc(c[1]); }).join(sep || " · ");
  }

  /* ---------- backdrop motifs (inline SVG, drawn per screen) ---------- */
  function ln(x1, y1, x2, y2) { return '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '"/>'; }
  function cc(cx, cy, r) { return '<circle cx="' + cx + '" cy="' + cy + '" r="' + r + '"/>'; }
  function pp(d) { return '<path d="' + d + '"/>'; }
  function dd(cx, cy, r) { return '<circle class="f" cx="' + cx + '" cy="' + cy + '" r="' + r + '"/>'; }
  function ee(cx, cy, rx, ry) { return '<ellipse cx="' + cx + '" cy="' + cy + '" rx="' + rx + '" ry="' + ry + '"/>'; }
  function rays(cx, cy, n, r1, r2, a0) {
    var s = "", i, a;
    for (i = 0; i < n; i++) {
      a = (a0 || 0) + i * 2 * Math.PI / n;
      s += ln((cx + Math.cos(a) * r1).toFixed(1), (cy + Math.sin(a) * r1).toFixed(1), (cx + Math.cos(a) * r2).toFixed(1), (cy + Math.sin(a) * r2).toFixed(1));
    }
    return s;
  }
  function dust(n, seed) {
    var s = "", i, x, y, r;
    for (i = 0; i < n; i++) {
      x = (Math.sin(i * 12.9898 + seed) * 43758.5453) % 1; if (x < 0) x += 1;
      y = (Math.sin(i * 78.233 + seed * 1.7) * 12543.123) % 1; if (y < 0) y += 1;
      r = 0.5 + ((i * 7) % 5) * 0.32;
      s += dd((x * 400).toFixed(1), (y * 800).toFixed(1), r.toFixed(2));
    }
    return s;
  }
  function candle(cx, cy, len) {
    var l = len || 70;
    return ln(cx, cy, cx, cy + l) + pp("M" + (cx - 9) + " " + (cy + l) + " H" + (cx + 9)) +
      pp("M" + cx + " " + (cy - 24) + " Q" + (cx + 8) + " " + (cy - 8) + " " + cx + " " + cy + " Q" + (cx - 8) + " " + (cy - 8) + " " + cx + " " + (cy - 24)) +
      rays(cx, cy - 12, 10, 12, 26, 0.1);
  }
  function chandelier(cx, cy, k) {
    var s = "", i;
    for (i = -3; i <= 3; i++) {
      s += ln(cx + i * 12 * k, cy, cx + i * 20 * k, cy + 56 * k);
      s += dd((cx + i * 20 * k).toFixed(1), (cy + 60 * k).toFixed(1), (1.8 * k).toFixed(1));
    }
    s += cc(cx, cy + 8 * k, 7 * k) + cc(cx, cy + 8 * k, 2.2 * k) +
      pp("M" + (cx - 70 * k) + " " + (cy + 56 * k) + " Q" + cx + " " + (cy + 92 * k) + " " + (cx + 70 * k) + " " + (cy + 56 * k));
    return s;
  }
  function candelabra(cx, cy) {
    var s = ln(cx, cy, cx, cy + 120) + pp("M" + (cx - 70) + " " + (cy + 120) + " H" + (cx + 70)), i;
    for (i = -2; i <= 2; i++) {
      s += pp("M" + cx + " " + (cy + 40) + " Q" + (cx + i * 40) + " " + (cy + 40) + " " + (cx + i * 40) + " " + (cy + 10));
      s += candle(cx + i * 40, cy - 30, 40);
    }
    return s;
  }
  function swags(y, k) {
    return pp("M0 " + y + " Q100 " + (y + 60 * k) + " 200 " + y + " Q300 " + (y + 60 * k) + " 400 " + y);
  }
  function svg(body) {
    return '<svg class="motif" viewBox="0 0 400 800" preserveAspectRatio="xMidYMid slice" aria-hidden="true">' + body + '</svg>';
  }

  var MOTIF = {
    proscenium: function () {
      return svg(
        pp("M36 800 V250 Q36 96 200 96 Q364 96 364 250 V800") +
        pp("M62 800 V262 Q62 132 200 132 Q338 132 338 262 V800") +
        pp("M36 210 Q118 286 200 210 Q282 286 364 210") +
        pp("M36 168 Q118 236 200 168 Q282 236 364 168") +
        pp("M36 96 Q36 58 72 42 H328 Q364 58 364 96") +
        pp("M62 262 Q84 420 70 800") + pp("M88 250 Q112 430 96 800") + pp("M116 232 Q136 440 124 800") +
        pp("M338 262 Q316 420 330 800") + pp("M312 250 Q288 430 304 800") + pp("M284 232 Q264 440 276 800") +
        chandelier(200, 150, 1) + dust(46, 3)
      );
    },
    curtain: function () {
      return svg(
        '<path class="v" d="M0 0 H150 Q120 260 96 800 H0 Z"/>' +
        '<path class="v" d="M400 0 H250 Q280 260 304 800 H400 Z"/>' +
        pp("M150 0 Q120 260 96 800") + pp("M118 0 Q92 280 70 800") + pp("M84 0 Q62 300 44 800") +
        pp("M250 0 Q280 260 304 800") + pp("M282 0 Q308 280 330 800") + pp("M316 0 Q338 300 356 800") +
        rays(200, 170, 16, 10, 58, 0.2) + rays(200, 170, 16, 64, 78, 0.2) +
        rays(140, 330, 12, 6, 34, 0.1) + rays(268, 300, 12, 6, 30, 0.3) + dust(40, 7)
      );
    },
    balustrade: function () {
      var s = pp("M0 560 H400") + pp("M0 592 H400") + pp("M0 800 V560"), i;
      for (i = 0; i < 9; i++) {
        var x = 22 + i * 44;
        s += pp("M" + x + " 560 Q" + (x + 10) + " 576 " + x + " 592") + ln(x + 22, 560, x + 22, 592);
      }
      return svg(s + candle(200, 300) + rays(200, 288, 14, 34, 52, 0.1) + dust(30, 11));
    },
    lattice: function () {
      return svg(
        pp("M90 120 H310 V520 H90 Z") + pp("M110 140 H290 V500 H110 Z") +
        pp("M200 120 V520") + pp("M90 320 H310") +
        pp("M90 120 Q200 60 310 120") +
        cc(200, 270, 58) + cc(200, 270, 40) + rays(200, 270, 12, 70, 96, 0.1) +
        dust(34, 5)
      );
    },
    strings: function () {
      var s = "", i;
      for (i = 0; i < 4; i++) s += ln(150 + i * 34, 0, 150 + i * 34, 800);
      s += pp("M96 800 Q150 600 120 400 Q100 200 150 0") + pp("M304 800 Q250 600 280 400 Q300 200 250 0");
      s += pp("M56 624 L344 540") + pp("M56 636 L344 552");
      return svg(s + dust(26, 9));
    },
    forest: function () {
      var s = cc(268, 150, 46) + cc(268, 150, 30) + rays(268, 150, 14, 58, 76, 0.1), i;
      for (i = 0; i < 7; i++) {
        var x = 20 + i * 60, t = 520 - (i % 3) * 44;
        s += ln(x, 800, x, t) + pp("M" + (x - 26) + " " + (t + 62) + " L" + x + " " + t + " L" + (x + 26) + " " + (t + 62)) +
          pp("M" + (x - 20) + " " + (t + 112) + " L" + x + " " + (t + 56) + " L" + (x + 20) + " " + (t + 112));
      }
      return svg(s + dust(36, 13));
    },
    hall: function () {
      return svg(
        swags(96, 1) + swags(150, 0.8) + swags(204, 0.6) +
        chandelier(200, 120, 1.2) + chandelier(96, 250, 0.6) + chandelier(304, 250, 0.6) +
        rays(200, 128, 20, 120, 150, 0.05) + dust(44, 17)
      );
    },
    ballroom: function () {
      var s = swags(84, 1) + swags(136, 0.8) + chandelier(200, 110, 1.3), i;
      for (i = 0; i < 26; i++) {
        var x = 20 + ((i * 53) % 360), y = 300 + ((i * 97) % 420);
        s += dd(x, y, 1.2 + (i % 3) * 0.6) + pp("M" + x + " " + y + " l6 10 l-6 10 l-6 -10 z");
      }
      return svg(s + dust(40, 19));
    },
    lake: function () {
      var s = "", i;
      for (i = 1; i <= 7; i++) s += ee(200, 420 + i * 36, 60 + i * 34, 10 + i * 7);
      s += cc(200, 190, 52) + cc(200, 190, 36) + rays(200, 190, 16, 64, 86, 0);
      s += pp("M120 420 Q200 380 280 420");
      return svg(s + dust(30, 23));
    },
    fan: function () {
      var s = "", i, a;
      for (i = 0; i <= 12; i++) {
        a = Math.PI * (1.05 + i * 0.075);
        s += ln(200, 700, (200 + Math.cos(a) * 330).toFixed(1), (700 + Math.sin(a) * 330).toFixed(1));
      }
      s += pp("M-130 700 A330 330 0 0 1 530 700") + pp("M-70 700 A270 270 0 0 1 470 700") + pp("M-10 700 A210 210 0 0 1 410 700");
      return svg(s + dust(28, 29));
    },
    lace: function () {
      var s = "", i, j;
      for (j = 0; j < 9; j++) for (i = 0; i <= 8; i++) {
        var x = i * 50 + (j % 2 ? 25 : 0), y = 80 + j * 86;
        s += pp("M" + x + " " + y + " q25 -30 50 0");
      }
      return svg(s + pp("M200 700 L200 420") + rays(200, 420, 12, 40, 90, 0.2) + dust(24, 31));
    },
    tambourine: function () {
      var s = cc(200, 400, 120) + cc(200, 400, 104) + cc(200, 400, 30), i;
      for (i = 0; i < 12; i++) {
        var a = i * Math.PI / 6;
        s += cc((200 + Math.cos(a) * 112).toFixed(1), (400 + Math.sin(a) * 112).toFixed(1), 7);
      }
      return svg(s + rays(200, 400, 24, 132, 152, 0) + dust(30, 37));
    },
    laurel: function () {
      var s = ln(200, 60, 200, 760), i;
      for (i = 0; i < 9; i++) {
        var y = 120 + i * 62;
        s += pp("M200 " + y + " q-34 -26 -68 0 q34 26 68 0") + pp("M200 " + y + " q34 -26 68 0 q-34 26 -68 0");
      }
      return svg(s + rays(200, 90, 18, 20, 60, 0) + dust(30, 41));
    },
    jasmine: function () {
      var s = "", pts = [[110, 160], [280, 240], [160, 360], [300, 470], [120, 560], [250, 680], [200, 90]];
      pts.forEach(function (p) {
        for (var k = 0; k < 5; k++) {
          var a = k * 2 * Math.PI / 5 - Math.PI / 2;
          s += pp("M" + p[0] + " " + p[1] + " q" + (Math.cos(a) * 16).toFixed(1) + " " + (Math.sin(a) * 16).toFixed(1) + " " + (Math.cos(a) * 30).toFixed(1) + " " + (Math.sin(a) * 30).toFixed(1));
        }
        s += cc(p[0], p[1], 4);
      });
      s += pp("M110 160 Q200 260 280 240") + pp("M160 360 Q230 420 300 470") + pp("M120 560 Q190 620 250 680");
      return svg(s + dust(26, 43));
    },
    interval: function () {
      return svg(
        '<path class="v" d="M0 0 H400 V300 Q300 360 200 300 Q100 360 0 300 Z"/>' +
        pp("M0 300 Q100 360 200 300 Q300 360 400 300") + pp("M0 250 Q100 310 200 250 Q300 310 400 250") +
        candelabra(200, 560) + dust(30, 47)
      );
    },
    stars: function () {
      return svg(
        pp("M60 800 L150 120 L250 120 L340 800") + pp("M120 800 L180 160 L220 160 L280 800") +
        rays(200, 110, 24, 30, 90, 0) + cc(200, 110, 14) + dust(70, 53)
      );
    }
  };
  var MOTIF_OF = { 1: "curtain", 2: "balustrade", 3: "lattice", 4: "strings", 5: "forest", 6: "hall", 7: "ballroom", 8: "lake", 9: "fan", 10: "lace", 11: "tambourine", 12: "laurel", 13: "jasmine" };
  function motifKey() {
    if (S.pos === COVER) return "proscenium";
    if (S.pos === INTER) return "interval";
    if (S.pos === FINALE) return "stars";
    var p = pieceAt(S.pos);
    return p ? MOTIF_OF[p.num] : "proscenium";
  }

  var CREST = '<svg viewBox="0 0 64 64" aria-hidden="true">' +
    '<circle cx="32" cy="32" r="30"/><circle cx="32" cy="32" r="25"/>' +
    '<path class="f" d="M32 6 L34.4 15.6 L32 17.4 L29.6 15.6 Z"/>' +
    '<path d="M24 24 V40 M32 20 V43 M40 24 V40"/>' +
    '<path d="M20 42 Q32 53 44 42"/><path d="M13 32 H18 M46 32 H51"/>' +
    '<path d="M24 24 Q32 17 40 24"/>' +
    '</svg>';

  /* ---------- screens ---------- */
  function coverHTML() {
    var next = S.pos > 0 ? S.pos : 1;
    var np = pieceAt(next);
    var resume = S.pos > 0;
    var label = resume ? ("继续 · 第 " + String(np ? np.num : 1).padStart(2, "0") + " 首") : "入席 · 从第一首开始";
    return '<section class="cover">' +
      '<div class="crest" aria-hidden="true">' + CREST + '</div>' +
      '<p class="eyebrow">Vienna Royal Symphony Orchestra</p>' +
      '<h1 tabindex="-1">' + esc(M.ensemble) + '</h1>' +
      '<p class="event">' + esc(M.event) + '</p>' +
      '<div class="rule" aria-hidden="true"></div>' +
      '<p class="meta-line">' + esc(M.date) + ' · ' + esc(M.city) + '<br>十三首 · 上半场六 / 下半场七</p>' +
      '<div class="cover-actions">' +
        '<button type="button" class="btn primary" id="start">' + label + '</button>' +
        (resume ? '<button type="button" class="btn quiet" id="restart">从第一首重新开始</button>' : "") +
        '<button type="button" class="btn quiet" id="open-program">节目单</button>' +
      '</div>' +
      '</section>';
  }

  function timelineHTML(p) {
    return '<div class="tl">' + p.timeline.map(function (t) {
      return '<div class="tl-node' + (t[2] ? " hot" : "") + '"><h3>' + esc(t[0]) + '</h3><p>' + esc(t[1]) + '</p></div>';
    }).join("") + '</div>';
  }

  function detail(label, en, body, open) {
    return '<details class="more"' + (open ? " open" : "") + '><summary><span>' + label + '<small>' + en + '</small></span></summary>' +
      '<div class="more-body">' + body + '</div></details>';
  }

  function pieceHTML(p) {
    var openAll = S.deep;
    var points = p.points.map(function (pt) {
      return "<li><b>" + esc(pt[0]) + "</b>" + esc(pt[1]) + "</li>";
    }).join("");
    var lyric = p.lyric ? detail("原文与译意", "TEXT",
      '<div class="lyric">' +
      '<p class="orig" lang="it">' + esc(p.lyric.orig) + '</p>' +
      '<p class="zh">' + esc(p.lyric.zh) + '</p>' +
      '<p class="note">' + esc(p.lyric.note) + '</p></div>', openAll) : "";
    return '<article class="piece" data-num="' + p.num + '" data-motif="' + MOTIF_OF[p.num] + '">' +
      '<header class="piece-head">' +
        '<p class="kicker"><span>' + partLabel(p.part) + '</span><span class="sep"></span><span class="dur">' + esc(p.dur) + '</span></p>' +
        '<div class="numeral" aria-hidden="true">' + String(p.num).padStart(2, "0") + '</div>' +
        '<h1 class="title" tabindex="-1">' + esc(p.title) + '</h1>' +
        '<p class="who">' + esc(p.who) + '</p>' +
        (p.primer ? '<p class="primer"><span>这是什么</span>' + esc(p.primer) + '</p>' : "") +
      '</header>' +
      '<section class="now" aria-label="此刻听什么"><h2>此刻听什么</h2><p>' + esc(p.now) + '</p></section>' +
      '<ol class="points">' + points + '</ol>' +
      '<blockquote class="quote"><span class="orn" aria-hidden="true"></span><p>' + esc(p.quote) + '</p></blockquote>' +
      detail("曲式", "FORM", timelineHTML(p), true) +
      detail("创作现场", "STORY", "<p>" + esc(p.story) + "</p>", openAll) +
      detail("此刻台上", "ON STAGE", "<p>" + esc(p.stage) + "</p>", openAll) +
      lyric +
      detail("听门道", "NOTES", "<p>" + esc(p.notes) + "</p>", openAll) +
      detail("细读", "ESSAY", "<p>" + esc(p.essay) + "</p>", openAll) +
      '<a class="search" href="' + searchURL(p.search) + '" target="_blank" rel="noopener">网易云搜这首 ↗</a>' +
      '</article>';
  }

  function interHTML() {
    var second = P.filter(function (p) { return p.part === 2; }).map(function (p) {
      return '<li><span class="n">' + String(p.num).padStart(2, "0") + '</span><span class="t">' + esc(p.title) + '</span><span class="d">' + esc(p.dur) + '</span></li>';
    }).join("");
    return '<section class="inter">' +
      '<p class="eyebrow">Intermission</p>' +
      '<h1 class="title" tabindex="-1">中场</h1>' +
      '<p class="who">下半场七首，全是舞曲、组曲和选段。</p>' +
      '<div class="clock" id="clock"><div class="time" id="clock-time">20:00</div><div class="state" id="clock-state">未开始</div></div>' +
      '<div class="clock-actions">' +
        '<button type="button" class="go" id="clock-toggle">开始</button>' +
        '<button type="button" id="clock-minus">−1 分</button>' +
        '<button type="button" id="clock-plus">+1 分</button>' +
        '<button type="button" id="clock-reset">重置</button>' +
      '</div>' +
      '<div class="presets"><button type="button" data-preset="900">15 分钟</button><button type="button" data-preset="1200">20 分钟</button><button type="button" data-preset="1500">25 分钟</button></div>' +
      '<h2 class="sub">下半场预告</h2><ol class="preview">' + second + '</ol>' +
      '</section>';
  }

  function finaleHTML() {
    var opts = '<option value="">— 选择一首 —</option>' + P.map(function (p) {
      return '<option value="' + esc(p.title) + '"' + (S.fav === p.title ? " selected" : "") + '>' + String(p.num).padStart(2, "0") + ' · ' + esc(p.title) + '</option>';
    }).join("");
    var enc = S.enc.map(function (e, i) {
      return '<li><b>' + esc(e.t) + '</b><span>' + esc(e.n) + '</span><button type="button" data-enc-del="' + i + '">删除</button></li>';
    }).join("");
    return '<section class="finale">' +
      '<p class="eyebrow">Curtain Call</p>' +
      '<h1 class="title" tabindex="-1">今晚听完了</h1>' +
      '<p class="who">已听 ' + doneCount() + ' / 13 首。趁记忆还热，把今晚留下。</p>' +
      '<div class="field"><label for="fav">最爱的一首</label><select id="fav">' + opts + '</select></div>' +
      '<div class="field"><label for="memo">一句话回忆</label><textarea id="memo" rows="3" maxlength="80" placeholder="哪个瞬间让你抬起了头？">' + esc(S.memo) + '</textarea></div>' +
      '<div class="field"><span class="label">返场速记</span>' +
        '<div class="encore-add"><input type="text" id="enc-title" placeholder="返场曲名" maxlength="30"><input type="text" id="enc-note" placeholder="一句印象" maxlength="40"><button type="button" id="enc-add">添加</button></div>' +
        '<ul class="enc" id="enc-list">' + enc + '</ul>' +
      '</div>' +
      '<div class="gen"><button type="button" class="btn primary" id="gen-card">生成回忆长图</button><button type="button" class="btn quiet" id="gen-text">复制文字版</button></div>' +
      '<div class="out" id="out"></div>' +
      '<p class="credits-line">' + creditsHTML() + '</p>' +
      '<p class="fine">长图与文字都只在本机生成，不上传任何服务器。</p>' +
      '</section>';
  }

  function render(pos) {
    if (pos === COVER) return coverHTML();
    if (pos === INTER) return interHTML();
    if (pos === FINALE) return finaleHTML();
    var p = pieceAt(pos);
    return p ? pieceHTML(p) : coverHTML();
  }

  /* ---------- chrome ---------- */
  var stage = document.getElementById("stage");
  var where = document.getElementById("where");
  var railFill = document.getElementById("rail-fill");
  var btnPrev = document.getElementById("btn-prev");
  var btnNext = document.getElementById("btn-next");
  var sweep = document.getElementById("sweep");
  var veil = document.getElementById("veil");
  var backdrop = document.getElementById("backdrop");
  var btnDark = document.getElementById("btn-dark");
  var btnDeep = document.getElementById("btn-deep");
  var btnMenu = document.getElementById("btn-menu");
  var drawer = document.getElementById("drawer");
  var dlist = document.getElementById("dlist");
  var dcredits = document.getElementById("dcredits");
  var busy = false;

  function chrome() {
    var p = pieceAt(S.pos);
    where.textContent = p ? ("第 " + String(p.num).padStart(2, "0") + " / 13 首") : (S.pos === INTER ? "中场" : (S.pos === FINALE ? "谢幕" : "开场"));
    railFill.style.width = (doneCount() / 13 * 100) + "%";
    btnPrev.disabled = S.pos === 0;
    btnPrev.textContent = S.pos === 1 ? "封面" : (S.pos === 8 ? "中场" : "上一首");
    var nx = S.pos + 1;
    var np = pieceAt(nx);
    if (S.pos === LAST) {
      btnNext.innerHTML = "回到开头";
    } else if (S.pos === 6) {
      btnNext.innerHTML = '下一首<small>中场休息</small>';
    } else if (S.pos === INTER) {
      btnNext.innerHTML = '下一首<small>07 · 《〈蝙蝠〉序曲》</small>';
    } else if (S.pos === 14) {
      btnNext.innerHTML = '下一首<small>谢幕 · 留下今晚</small>';
    } else if (np) {
      btnNext.innerHTML = '下一首<small>' + String(np.num).padStart(2, "0") + " · " + esc(np.title) + '</small>';
    } else {
      btnNext.innerHTML = "下一首";
    }
    btnDark.setAttribute("aria-pressed", S.dark ? "true" : "false");
    btnDeep.setAttribute("aria-pressed", S.deep ? "true" : "false");
    document.documentElement.classList.toggle("dark", !!S.dark);
    document.documentElement.classList.toggle("deep", !!S.deep);
    document.documentElement.classList.toggle("at-cover", S.pos === COVER);
  }

  function paintBackdrop() {
    var key = motifKey();
    backdrop.innerHTML = MOTIF[key]();
    backdrop.setAttribute("data-motif", key);
  }

  function stagger() {
    var kids = stage.children;
    for (var i = 0; i < kids.length; i++) kids[i].style.setProperty("--d", i);
  }

  function paint() {
    stage.innerHTML = render(S.pos);
    stagger();
    chrome();
    paintBackdrop();
    bind();
    if (S.pos === INTER) tickClock();
  }

  function go(pos, instant) {
    if (busy || pos === S.pos || pos < 0 || pos > LAST) return;
    var cur = pieceAt(S.pos);
    if (cur && pos > S.pos) S.done[cur.num] = true;
    if (pos === COVER) S.done = {};
    S.pos = pos;
    save();
    if (instant) { paint(); focusTitle(); return; }
    busy = true;
    stage.classList.add("leaving");
    veil.classList.remove("on");
    void veil.offsetWidth;
    veil.classList.add("on");
    sweep.classList.remove("on");
    void sweep.offsetWidth;
    sweep.classList.add("on");
    window.setTimeout(function () {
      window.scrollTo(0, 0);
      stage.classList.remove("leaving");
      stage.classList.add("entering");
      paint();
      focusTitle();
      window.setTimeout(function () { stage.classList.remove("entering"); busy = false; }, 700);
    }, 340);
  }

  function focusTitle() {
    var t = stage.querySelector(".title, .cover h1");
    if (t && t.focus) { try { t.focus({ preventScroll: true }); } catch (e) { t.focus(); } }
  }

  /* ---------- drawer ---------- */
  function buildDrawer() {
    var html = "";
    var parts = [[1, "上半场"], [2, "下半场"]];
    parts.forEach(function (pr) {
      html += '<li class="grp">' + pr[1] + '</li>';
      P.forEach(function (p) {
        if (p.part !== pr[0]) return;
        var cur = pieceAt(S.pos) === p;
        var done = !!S.done[p.num];
        html += '<li class="' + (cur ? "cur " : "") + (done ? "done" : "") + '"><button type="button" data-jump="' + posOf(p.num) + '">' +
          '<span class="n">' + String(p.num).padStart(2, "0") + '</span>' +
          '<span class="t">' + esc(p.title) + '</span>' +
          '<span class="m">' + (done ? "已听" : esc(p.dur)) + '</span></button></li>';
      });
      if (pr[0] === 1) html += '<li class="grp">中场休息</li><li><button type="button" data-jump="7"><span class="n">—</span><span class="t">中场</span><span class="m">倒计时</span></button></li>';
    });
    html += '<li class="grp">谢幕</li><li><button type="button" data-jump="15"><span class="n">—</span><span class="t">今晚听完了</span><span class="m">回忆</span></button></li>';
    dlist.innerHTML = html;
    dcredits.innerHTML = creditsHTML();
  }
  function openDrawer() { buildDrawer(); drawer.classList.add("open"); }
  function closeDrawer() { drawer.classList.remove("open"); }

  /* ---------- intermission clock ---------- */
  var clockTimer = null;
  function clockLeft() {
    if (S.clock.endsAt) return Math.max(0, Math.round((S.clock.endsAt - Date.now()) / 1000));
    return S.clock.dur;
  }
  function fmt(sec) {
    var m = Math.floor(sec / 60), s = sec % 60;
    return String(m).padStart(2, "0") + ":" + String(s).padStart(2, "0");
  }
  function tickClock() {
    var box = document.getElementById("clock");
    if (!box) { if (clockTimer) { clearInterval(clockTimer); clockTimer = null; } return; }
    var left = clockLeft();
    var running = !!S.clock.endsAt;
    document.getElementById("clock-time").textContent = fmt(left);
    var state = document.getElementById("clock-state");
    var toggle = document.getElementById("clock-toggle");
    if (running && left === 0) {
      state.textContent = "该回座了";
      toggle.textContent = "重新开始";
      box.classList.add("done");
      if (!box.dataset.beeped) { box.dataset.beeped = "1"; beep(); }
    } else if (running) {
      state.textContent = "倒计时中";
      toggle.textContent = "暂停";
      box.classList.remove("done");
    } else {
      state.textContent = S.clock.paused ? "已暂停" : "未开始";
      toggle.textContent = "开始";
      box.classList.remove("done");
    }
  }
  function ensureClockTimer() {
    if (!clockTimer) clockTimer = window.setInterval(tickClock, 500);
  }
  function shiftClock(delta) {
    if (S.clock.endsAt) {
      var left = clockLeft();
      var next = Math.max(60, Math.min(3600, left + delta));
      S.clock.endsAt = Date.now() + next * 1000;
    } else {
      S.clock.dur = Math.max(60, Math.min(3600, S.clock.dur + delta));
    }
    save(); tickClock();
  }
  function beep() {
    try {
      var C = window.AudioContext || window.webkitAudioContext;
      if (!C) return;
      var ctx = new C(), o = ctx.createOscillator(), g = ctx.createGain();
      o.type = "sine"; o.frequency.value = 660;
      g.gain.setValueAtTime(0.0001, ctx.currentTime);
      g.gain.exponentialRampToValueAtTime(0.12, ctx.currentTime + 0.05);
      g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 0.9);
      o.connect(g); g.connect(ctx.destination);
      o.start(); o.stop(ctx.currentTime + 1);
    } catch (e) {}
  }

  /* ---------- finale ---------- */
  function textVersion() {
    var lines = [];
    lines.push("【现场伴听】" + M.ensemble + " " + M.event);
    lines.push(M.date + " · " + M.city);
    lines.push("");
    P.forEach(function (p) { lines.push(String(p.num).padStart(2, "0") + " " + p.title + (S.done[p.num] ? " ✓" : "")); });
    lines.push("");
    if (S.fav) lines.push("最爱的一首：" + S.fav);
    if (S.memo) lines.push("一句话回忆：" + S.memo);
    S.enc.forEach(function (e) { lines.push("返场：" + e.t + " —— " + e.n); });
    lines.push("");
    lines.push("已听 " + doneCount() + " / 13 首");
    return lines.join("\n");
  }
  function wrap(g, text, maxWidth) {
    var out = [], line = "";
    for (var i = 0; i < text.length; i++) {
      var test = line + text[i];
      if (g.measureText(test).width > maxWidth && line) { out.push(line); line = text[i]; } else { line = test; }
    }
    if (line) out.push(line);
    return out;
  }
  function drawCard() {
    var W = 1080, H = 1920;
    var c = document.createElement("canvas");
    c.width = W; c.height = H;
    var g = c.getContext("2d");
    var lg = g.createLinearGradient(0, 0, 0, H);
    lg.addColorStop(0, "#140f0a"); lg.addColorStop(1, "#090706");
    g.fillStyle = lg; g.fillRect(0, 0, W, H);
    var rg = g.createRadialGradient(W * 0.5, 0, 0, W * 0.5, 0, W * 0.95);
    rg.addColorStop(0, "rgba(233,211,164,.20)"); rg.addColorStop(1, "rgba(201,165,106,0)");
    g.fillStyle = rg; g.fillRect(0, 0, W, H);
    g.strokeStyle = "rgba(201,165,106,.42)"; g.lineWidth = 2; g.strokeRect(46, 46, W - 92, H - 92);
    g.strokeStyle = "rgba(201,165,106,.16)"; g.lineWidth = 1; g.strokeRect(58, 58, W - 116, H - 116);

    var serif = '"Songti SC","Noto Serif SC","Source Han Serif SC","STSong","SimSun",Georgia,serif';
    var sans = '-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif';

    g.textBaseline = "alphabetic";
    g.fillStyle = "#c9a56a"; g.font = "600 26px " + serif;
    g.fillText("VIENNA ROYAL SYMPHONY ORCHESTRA", 110, 170);
    g.fillStyle = "#fbf5e7"; g.font = "700 62px " + serif;
    g.fillText(M.ensemble, 110, 262);
    g.fillStyle = "#e9d3a4"; g.font = "700 46px " + serif;
    g.fillText(M.event, 110, 334);
    g.fillStyle = "#9c907d"; g.font = "400 28px " + serif;
    g.fillText(M.date + " · " + M.city + " · 已听 " + doneCount() + " / 13 首", 110, 396);

    g.strokeStyle = "rgba(201,165,106,.3)"; g.lineWidth = 1;
    g.beginPath(); g.moveTo(110, 440); g.lineTo(W - 110, 440); g.stroke();

    var y = 520;
    for (var i = 0; i < P.length; i++) {
      var p = P[i];
      var fav = S.fav === p.title;
      if (fav) {
        g.fillStyle = "rgba(201,165,106,.16)";
        g.fillRect(96, y - 44, W - 192, 62);
        g.fillStyle = "#e9d3a4"; g.fillRect(96, y - 44, 5, 62);
      }
      g.fillStyle = "#c9a56a"; g.font = "600 26px " + serif;
      g.fillText(String(p.num).padStart(2, "0"), 118, y);
      g.fillStyle = fav ? "#e9d3a4" : "#f2ead9"; g.font = "600 36px " + serif;
      g.fillText(p.title, 190, y);
      if (S.done[p.num]) {
        g.fillStyle = "#c9a56a"; g.font = "400 26px " + serif;
        g.fillText("✓", W - 150, y);
      }
      y += 72;
    }

    var my = y + 26;
    g.strokeStyle = "rgba(201,165,106,.3)";
    g.beginPath(); g.moveTo(110, my - 30); g.lineTo(W - 110, my - 30); g.stroke();
    g.fillStyle = "#c9a56a"; g.font = "600 26px " + serif;
    g.fillText("一句话回忆", 110, my + 18);
    var memo = (S.memo || "").trim() || "（今晚没写下什么，但记得那个瞬间。）";
    g.fillStyle = "#f2ead9"; g.font = "400 38px " + serif;
    var lines = wrap(g, memo, W - 220).slice(0, 5);
    for (var j = 0; j < lines.length; j++) g.fillText(lines[j], 110, my + 78 + j * 56);

    g.fillStyle = "#6f6657"; g.font = "400 24px " + sans;
    g.fillText("现场伴听 · " + M.date + " · " + M.city, 110, H - 96);
    return c.toDataURL("image/png");
  }

  /* ---------- events ---------- */
  function bind() {
    var start = document.getElementById("start");
    if (start) start.addEventListener("click", function () { go(S.pos > 0 ? S.pos : 1); });
    var restart = document.getElementById("restart");
    if (restart) restart.addEventListener("click", function () { S.done = {}; save(); go(1); });
    var openProgram = document.getElementById("open-program");
    if (openProgram) openProgram.addEventListener("click", openDrawer);

    if (S.pos === INTER) {
      ensureClockTimer();
      document.getElementById("clock-toggle").addEventListener("click", function () {
        var box = document.getElementById("clock");
        if (S.clock.endsAt && clockLeft() > 0) {
          S.clock.dur = clockLeft(); S.clock.endsAt = 0; S.clock.paused = true;
        } else {
          S.clock.endsAt = Date.now() + S.clock.dur * 1000; S.clock.paused = false;
          if (box) delete box.dataset.beeped;
        }
        save(); tickClock();
      });
      document.getElementById("clock-minus").addEventListener("click", function () { shiftClock(-60); });
      document.getElementById("clock-plus").addEventListener("click", function () { shiftClock(60); });
      document.getElementById("clock-reset").addEventListener("click", function () {
        S.clock = { dur: 1200, endsAt: 0, paused: false }; save(); tickClock();
      });
      Array.prototype.forEach.call(document.querySelectorAll("[data-preset]"), function (b) {
        b.addEventListener("click", function () {
          S.clock.dur = parseInt(b.getAttribute("data-preset"), 10);
          S.clock.paused = false;
          S.clock.endsAt = Date.now() + S.clock.dur * 1000;
          var box = document.getElementById("clock"); if (box) delete box.dataset.beeped;
          save(); tickClock();
        });
      });
    } else if (clockTimer) { clearInterval(clockTimer); clockTimer = null; }

    if (S.pos === FINALE) {
      var fav = document.getElementById("fav");
      fav.addEventListener("change", function () { S.fav = fav.value; save(); });
      var memo = document.getElementById("memo");
      memo.addEventListener("input", function () { S.memo = memo.value; save(); });
      var encAdd = document.getElementById("enc-add");
      encAdd.addEventListener("click", function () {
        var t = document.getElementById("enc-title").value.trim();
        var n = document.getElementById("enc-note").value.trim();
        if (!t) { document.getElementById("enc-title").focus(); return; }
        S.enc.push({ t: t, n: n });
        save();
        paint();
      });
      document.getElementById("enc-list").addEventListener("click", function (ev) {
        var b = ev.target.closest ? ev.target.closest("[data-enc-del]") : null;
        if (!b) return;
        S.enc.splice(parseInt(b.getAttribute("data-enc-del"), 10), 1);
        save(); paint();
      });
      document.getElementById("gen-card").addEventListener("click", function () {
        var url = drawCard();
        var out = document.getElementById("out");
        out.innerHTML = '<img alt="今晚的回忆长图" src="' + url + '">' +
          '<div class="row"><a href="' + url + '" download="concert-' + M.date.replace(/\./g, "-") + '.png">下载长图</a></div>' +
          '<p class="tip">手机长按图片即可保存。</p>';
      });
      document.getElementById("gen-text").addEventListener("click", function () {
        var txt = textVersion();
        var out = document.getElementById("out");
        out.innerHTML = "<pre>" + esc(txt) + "</pre><p class=\"tip\">" +
          (navigator.clipboard ? "已复制到剪贴板。" : "长按上方文字全选复制。") + "</p>";
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(txt).catch(function () {});
        }
      });
    }
  }

  btnNext.addEventListener("click", function () { go(S.pos === LAST ? COVER : S.pos + 1); });
  btnPrev.addEventListener("click", function () { go(S.pos - 1); });
  btnDark.addEventListener("click", function () { S.dark = !S.dark; save(); chrome(); });
  btnDeep.addEventListener("click", function () { S.deep = !S.deep; save(); paint(); });
  btnMenu.addEventListener("click", openDrawer);
  document.getElementById("drawer-close").addEventListener("click", closeDrawer);
  drawer.addEventListener("click", function (ev) { if (ev.target === drawer) closeDrawer(); });
  dlist.addEventListener("click", function (ev) {
    var b = ev.target.closest ? ev.target.closest("[data-jump]") : null;
    if (!b) return;
    closeDrawer();
    go(parseInt(b.getAttribute("data-jump"), 10), true);
  });
  document.getElementById("drawer-reset").addEventListener("click", function () {
    S.done = {}; S.pos = 0; S.fav = ""; S.memo = ""; S.enc = [];
    S.clock = { dur: 1200, endsAt: 0, paused: false };
    save(); closeDrawer(); paint();
  });

  document.addEventListener("keydown", function (ev) {
    if (drawer.classList.contains("open")) { if (ev.key === "Escape") closeDrawer(); return; }
    if (ev.target && /INPUT|TEXTAREA|SELECT/.test(ev.target.tagName)) return;
    if (ev.key === "ArrowRight") go(S.pos === LAST ? COVER : S.pos + 1);
    if (ev.key === "ArrowLeft") go(S.pos - 1);
  });

  var tx = 0, ty = 0, tracking = false;
  stage.addEventListener("touchstart", function (ev) {
    if (ev.touches.length !== 1) { tracking = false; return; }
    tx = ev.touches[0].clientX; ty = ev.touches[0].clientY; tracking = true;
  }, { passive: true });
  stage.addEventListener("touchend", function (ev) {
    if (!tracking) return;
    tracking = false;
    var t = ev.changedTouches[0];
    var dx = t.clientX - tx, dy = t.clientY - ty;
    if (Math.abs(dx) > 70 && Math.abs(dx) > Math.abs(dy) * 2) {
      if (dx < 0) go(S.pos === LAST ? COVER : S.pos + 1); else go(S.pos - 1);
    }
  }, { passive: true });

  var wakeLock = null;
  function keepAwake() {
    if (!navigator.wakeLock || !navigator.wakeLock.request) return;
    navigator.wakeLock.request("screen").then(function (l) { wakeLock = l; }).catch(function () {});
  }
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "visible") keepAwake();
  });

  paint();
  if (S.pos === INTER) ensureClockTimer();
  keepAwake();
})();
</script>
</body>
</html>
"""


def main() -> None:
    html = PAGE.replace("__DATA__", DATA_JSON)
    assert "__DATA__" not in html
    OUT.write_text(html, encoding="utf-8")
    print(f"WROTE {OUT} ({OUT.stat().st_size} bytes, {len(PIECES)} pieces)")


if __name__ == "__main__":
    main()
