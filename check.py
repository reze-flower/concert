#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CDP check for the live-concert companion site: layout, flow, interactions."""
from __future__ import annotations

import asyncio
import base64
import json
from pathlib import Path
from urllib.request import urlopen

import websockets

HERE = Path(__file__).resolve().parent
HTML = HERE / "index.html"
PORT = 9339
KEY = "concert:2026-12-29:v1"

VOCAL = {3, 5, 10, 11}
EXPECTED_TITLES = [
    "《春节序曲》", "《〈狄托的仁慈〉序曲》", "《你们可知道什么是爱情》",
    "《引子与回旋随想曲》", "《维利亚之歌》", "《〈地狱中的奥菲欧〉序曲》",
    "《〈蝙蝠〉序曲》", "《天鹅湖》圆舞曲", "《卡门》组曲",
    "《哈巴涅拉》", "《吉普赛之歌》", "《春之声圆舞曲》", "《茉莉花》",
]


def js(expr: str) -> str:
    return expr


GEOM = r"""
(() => {
  const de = document.documentElement;
  const vw = window.innerWidth;
  const inScroller = el => {
    let p = el.parentElement;
    while (p && p !== document.body) {
      const cs = getComputedStyle(p);
      if ((cs.overflowX === 'auto' || cs.overflowX === 'scroll') && p.scrollWidth > p.clientWidth + 1) return true;
      p = p.parentElement;
    }
    return false;
  };
  const offenders = [...document.querySelectorAll('main *')].filter(el => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) return false;
    if (inScroller(el)) return false;
    return r.right > vw + 1 || r.left < -1;
  }).slice(0, 6).map(el => [el.tagName, String(el.className).slice(0, 40), Math.round(el.getBoundingClientRect().left), Math.round(el.getBoundingClientRect().right)]);
  const tl = document.querySelector('.tl');
  const nav = document.getElementById('nav');
  const nvr = nav.getBoundingClientRect();
  const bd = document.getElementById('backdrop');
  return {
    vw, scrollWidth: de.scrollWidth, scrollHeight: de.scrollHeight,
    overflow: de.scrollWidth > vw + 1, offenders,
    where: document.getElementById('where').textContent,
    rail: document.getElementById('rail-fill').style.width,
    next: document.getElementById('btn-next').innerText,
    prev: document.getElementById('btn-prev').innerText,
    prevDisabled: document.getElementById('btn-prev').disabled,
    navBottom: Math.round(nvr.bottom), viewportH: window.innerHeight,
    navInside: nvr.bottom <= window.innerHeight + 1 && nvr.top >= 0,
    navVisible: getComputedStyle(nav).display !== 'none',
    atCover: document.documentElement.classList.contains('at-cover'),
    scene: bd ? bd.getAttribute('data-scene') : null,
    washes: bd ? bd.querySelectorAll('.wash').length : 0,
    washOn: bd ? bd.querySelectorAll('.wash.on').length : 0,
    patOn: bd ? bd.querySelectorAll('.wash.on .pat').length : 0,
    patShapes: bd ? bd.querySelectorAll('.pat *').length : 0,
    strokes: bd ? Array.from(bd.querySelectorAll('.pat *')).filter(function (e) { var s = getComputedStyle(e).stroke; return s && s !== 'none' && s !== 'rgba(0, 0, 0, 0)'; }).length : 0,
    tlScrollable: tl ? tl.scrollWidth > tl.clientWidth + 1 : null,
    tlNodes: tl ? tl.children.length : 0,
    title: document.title,
    dark: document.documentElement.classList.contains('dark'),
    deep: document.documentElement.classList.contains('deep'),
    stageClasses: document.getElementById('stage').className,
  };
})()
"""

CARD = r"""
(() => {
  const p = document.querySelector('article.piece');
  if (!p) return null;
  const num = p.dataset.num;
  return {
    num: Number(num),
    title: p.querySelector('.title').textContent,
    who: p.querySelector('.who').textContent,
    kicker: p.querySelector('.kicker').innerText,
    numeral: p.querySelector('.numeral').textContent,
    primer: p.querySelector('.primer') ? p.querySelector('.primer').textContent : null,
    now: p.querySelector('.now p').textContent,
    points: [...p.querySelectorAll('.points li')].map(li => [li.querySelector('b').textContent, li.childNodes[1] ? li.childNodes[1].textContent : '']),
    quote: p.querySelector('.quote p').textContent,
    tl: [...p.querySelectorAll('.tl-node')].map(n => [n.querySelector('h3').textContent, n.querySelector('p').textContent, n.classList.contains('hot')]),
    details: [...p.querySelectorAll('details.more')].map(d => [d.querySelector('summary span').textContent, d.open]),
    lyric: p.querySelector('.lyric') ? {
      orig: p.querySelector('.lyric .orig').textContent,
      zh: p.querySelector('.lyric .zh').textContent,
      note: p.querySelector('.lyric .note').textContent,
    } : null,
    search: p.querySelector('a.search') ? p.querySelector('a.search').href : null,
    cardOverflow: (() => { const r = p.getBoundingClientRect(); return r.right > window.innerWidth + 1; })(),
  };
})()
"""


async def main() -> None:
    targets = json.loads(urlopen(f"http://127.0.0.1:{PORT}/json/list").read())
    target = next(t for t in targets if t["type"] == "page")
    async with websockets.connect(target["webSocketDebuggerUrl"], max_size=None) as ws:
        counter = 0
        exceptions: list[str] = []

        async def send(method: str, params: dict | None = None) -> dict:
            nonlocal counter
            counter += 1
            ident = counter
            await ws.send(json.dumps({"id": ident, "method": method, "params": params or {}}))
            while True:
                message = json.loads(await ws.recv())
                if message.get("method") == "Runtime.exceptionThrown":
                    exceptions.append(json.dumps(message["params"]["exceptionDetails"].get("text")))
                if message.get("id") == ident:
                    if "error" in message:
                        raise RuntimeError(message["error"])
                    return message.get("result", {})

        async def evaluate(expression: str):
            result = await send("Runtime.evaluate", {"expression": expression, "returnByValue": True, "awaitPromise": True})
            if result.get("exceptionDetails"):
                raise RuntimeError(json.dumps(result["exceptionDetails"])[:600])
            return result.get("result", {}).get("value")

        async def viewport(width: int, height: int, mobile: bool) -> None:
            await send("Emulation.setDeviceMetricsOverride", {
                "width": width, "height": height, "deviceScaleFactor": 1,
                "mobile": mobile, "screenWidth": width, "screenHeight": height,
            })
            await asyncio.sleep(0.3)

        async def shot(name: str) -> None:
            data = await send("Page.captureScreenshot", {"format": "png"})
            (HERE / f"_shot-{name}.png").write_bytes(base64.b64decode(data["data"]))

        await send("Page.enable")
        await send("Runtime.enable")
        await viewport(390, 844, True)
        await send("Page.navigate", {"url": HTML.as_uri()})
        await asyncio.sleep(1.0)
        await evaluate("localStorage.clear(); location.reload();")
        await asyncio.sleep(1.0)

        report: dict = {"problems": []}
        problems = report["problems"]
        scenes: set = set()

        # ---- cover ----
        cover = await evaluate(GEOM)
        cover_text = await evaluate("document.querySelector('.cover').innerText")
        report["cover"] = {"geom": cover, "text_head": cover_text[:400]}
        if cover["overflow"] or cover["offenders"]:
            problems.append(f"cover overflow {cover['scrollWidth']}>{cover['vw']} {cover['offenders']}")
        if not cover["prevDisabled"]:
            problems.append("prev should be disabled on cover")
        if cover["navVisible"]:
            problems.append("nav should be hidden on cover")
        if cover["scene"] != "proscenium" or cover["washes"] != 2 or cover["washOn"] != 1 or cover["patOn"] != 1 or cover["patShapes"] < 12 or cover["strokes"] != 0:
            problems.append(f"cover scene wrong: {cover['scene']} washes={cover['washes']} on={cover['washOn']} patOn={cover['patOn']} shapes={cover['patShapes']} strokes={cover['strokes']}")
        scenes.add(cover["scene"])
        await shot("01-cover-mobile")

        # ---- walk all 15 positions ----
        cards = []
        for pos in range(1, 16):
            prev_where = await evaluate("document.getElementById('where').textContent")
            await evaluate(f"document.getElementById('btn-next').click()")
            for _ in range(10):
                await asyncio.sleep(0.55)
                w = await evaluate("document.getElementById('where').textContent")
                cls = await evaluate("document.getElementById('stage').className")
                if w != prev_where and "leaving" not in cls and "entering" not in cls:
                    break
            geom = await evaluate(GEOM)
            if geom["overflow"] or geom["offenders"]:
                problems.append(f"pos {pos} overflow {geom['scrollWidth']}>{geom['vw']} {geom['offenders']}")
            if not geom["navInside"]:
                problems.append(f"pos {pos} nav not inside viewport {geom['navBottom']}/{geom['viewportH']}")
            if not geom["scene"] or geom["washOn"] != 1 or geom["patOn"] != 1 or geom["patShapes"] < 8 or geom["strokes"] != 0:
                problems.append(f"pos {pos} scene missing: {geom['scene']} on={geom['washOn']} patOn={geom['patOn']} shapes={geom['patShapes']} strokes={geom['strokes']}")
            scenes.add(geom["scene"])
            if pos == 7:
                inter_text = await evaluate("document.querySelector('.inter').innerText")
                report["intermission"] = {"geom": geom, "text": inter_text[:400]}
                await shot("07-intermission")
                continue
            if pos == 15:
                fin_text = await evaluate("document.querySelector('.finale').innerText")
                report["finale"] = {"geom": geom, "text": fin_text[:400]}
                continue
            card = await evaluate(CARD)
            cards.append(card)
            if geom["tlNodes"] < 4:
                problems.append(f"pos {pos} timeline nodes {geom['tlNodes']}")
            if card["cardOverflow"]:
                problems.append(f"pos {pos} card overflows viewport")
            if pos in (1, 3, 6, 10, 13):
                await shot(f"pos{pos:02d}")

        report["cards"] = cards
        report["scenes"] = sorted(scenes)
        if len(scenes) < 16:
            problems.append(f"expected 16 distinct scenes, got {len(scenes)}: {sorted(scenes)}")
        titles = [c["title"] for c in cards]
        if titles != EXPECTED_TITLES:
            problems.append(f"title order mismatch: {titles}")
        for c in cards:
            if len(c["points"]) < 3:
                problems.append(f"#{c['num']} has {len(c['points'])} points")
            if not c["now"] or not c["quote"] or not c["who"]:
                problems.append(f"#{c['num']} missing now/quote/who")
            if len(c["tl"]) < 4:
                problems.append(f"#{c['num']} timeline too short")
            labels = [d[0] for d in c["details"]]
            joined = " ".join(labels)
            if "曲式" not in joined or "创作现场" not in joined or "此刻台上" not in joined or "听门道" not in joined or "细读" not in joined:
                problems.append(f"#{c['num']} missing detail sections: {labels}")
            if "摇滚" in joined:
                problems.append(f"#{c['num']} still has rock section: {labels}")
            if (c["num"] in VOCAL) != (c["lyric"] is not None):
                problems.append(f"#{c['num']} lyric presence wrong")
            if c["num"] in VOCAL and c["lyric"] and (not c["lyric"]["orig"] or not c["lyric"]["zh"]):
                problems.append(f"#{c['num']} lyric incomplete")
            if not c["search"] or "music.163.com" not in c["search"]:
                problems.append(f"#{c['num']} search link missing")

        # ---- done marks after walking ----
        done = await evaluate("JSON.parse(localStorage.getItem('%s')||'{}').done" % KEY)
        report["done_after_walk"] = done
        if len(done) != 13:
            problems.append(f"expected 13 done, got {len(done)}")

        # ---- finale interactions ----
        await evaluate("""(() => {
          const fav = document.getElementById('fav');
          fav.value = '《哈巴涅拉》';
          fav.dispatchEvent(new Event('change', {bubbles:true}));
          const memo = document.getElementById('memo');
          memo.value = '低音往下滑的那一刻，我抬起了头。';
          memo.dispatchEvent(new Event('input', {bubbles:true}));
          document.getElementById('enc-title').value = '《蓝色多瑙河》';
          document.getElementById('enc-note').value = '全场一起拍手';
          document.getElementById('enc-add').click();
        })()""")
        await asyncio.sleep(0.2)
        enc = await evaluate("[...document.querySelectorAll('#enc-list li')].map(li => li.innerText)")
        report["encore"] = enc
        if len(enc) != 1:
            problems.append(f"encore add failed: {enc}")
        await evaluate("document.getElementById('gen-card').click()")
        await asyncio.sleep(0.5)
        card_img = await evaluate("(() => { const i = document.querySelector('#out img'); return i ? {src: i.src.slice(0,30), w: i.naturalWidth, h: i.naturalHeight, dl: !!document.querySelector('#out a[download]')} : null; })()")
        report["card_img"] = card_img
        if not card_img or card_img["w"] != 1080 or card_img["h"] != 1920:
            problems.append(f"card image wrong: {card_img}")
        if card_img:
            data_url = await evaluate("document.querySelector('#out img').src")
            (HERE / "_shot-card.png").write_bytes(base64.b64decode(data_url.split(",", 1)[1]))
        await evaluate("document.getElementById('gen-text').click()")
        await asyncio.sleep(0.3)
        text_out = await evaluate("document.querySelector('#out pre') ? document.querySelector('#out pre').textContent : null")
        report["text_version"] = text_out
        if not text_out or "《哈巴涅拉》" not in text_out or "蓝色多瑙河" not in text_out:
            problems.append("text version incomplete")
        await shot("15-finale")

        # ---- reload persistence ----
        await evaluate("location.reload();")
        await asyncio.sleep(1.1)
        persisted = await evaluate("(() => ({pos: JSON.parse(localStorage.getItem('%s')).pos, fav: JSON.parse(localStorage.getItem('%s')).fav, memo: JSON.parse(localStorage.getItem('%s')).memo, enc: JSON.parse(localStorage.getItem('%s')).enc.length, where: document.getElementById('where').textContent}))()" % (KEY, KEY, KEY, KEY))
        report["persisted"] = persisted
        if persisted["pos"] != 15 or persisted["fav"] != "《哈巴涅拉》" or persisted["enc"] != 1:
            problems.append(f"persistence failed: {persisted}")

        # ---- drawer ----
        await evaluate("document.getElementById('btn-menu').click()")
        await asyncio.sleep(0.3)
        drawer = await evaluate("""(() => ({
          open: document.getElementById('drawer').classList.contains('open'),
          items: [...document.querySelectorAll('#dlist li button')].map(b => b.innerText.replace(/\\n/g, ' | ')),
          doneMarks: document.querySelectorAll('#dlist li.done').length,
        }))()""")
        report["drawer"] = drawer
        if not drawer["open"] or drawer["doneMarks"] != 13:
            problems.append(f"drawer wrong: open={drawer['open']} done={drawer['doneMarks']}")
        await shot("drawer")
        await evaluate("document.querySelector('#dlist [data-jump=\"3\"]').click()")
        await asyncio.sleep(0.6)
        jumped = await evaluate(GEOM)
        report["after_jump"] = {"where": jumped["where"], "title": await evaluate("document.querySelector('.title').textContent")}
        if jumped["where"] != "第 03 / 13 首":
            problems.append(f"drawer jump failed: {jumped['where']}")

        # ---- deep mode ----
        await evaluate("document.getElementById('btn-deep').click()")
        await asyncio.sleep(0.4)
        deep = await evaluate("""(() => ({
          deep: document.documentElement.classList.contains('deep'),
          open: [...document.querySelectorAll('details.more')].map(d => d.open),
        }))()""")
        report["deep"] = deep
        if not deep["deep"] or not all(deep["open"]):
            problems.append(f"deep mode did not open all: {deep}")
        await shot("deep-pos03")
        await evaluate("document.getElementById('btn-deep').click()")
        await asyncio.sleep(0.3)

        # ---- dark mode ----
        await evaluate("document.getElementById('btn-dark').click()")
        await asyncio.sleep(0.3)
        dark = await evaluate("(() => ({dark: document.documentElement.classList.contains('dark'), bg: getComputedStyle(document.body).backgroundImage.slice(0,60), ink: getComputedStyle(document.querySelector('.title')).color}))()")
        report["dark"] = dark
        if not dark["dark"]:
            problems.append("dark mode not applied")
        await shot("dark-pos03")
        await evaluate("document.getElementById('btn-dark').click()")

        # ---- intermission clock ----
        await evaluate("document.getElementById('btn-menu').click()")
        await asyncio.sleep(0.2)
        await evaluate("document.querySelector('#dlist [data-jump=\"7\"]').click()")
        await asyncio.sleep(0.6)
        def secs(text: str) -> int:
            minutes, seconds = text.split(":")
            return int(minutes) * 60 + int(seconds)

        async def clock_state() -> dict:
            return await evaluate("(() => ({time: document.getElementById('clock-time').textContent, state: document.getElementById('clock-state').textContent, toggle: document.getElementById('clock-toggle').textContent}))()")

        await evaluate("document.getElementById('clock-toggle').click()")
        await asyncio.sleep(1.6)
        clock = await clock_state()
        report["clock_running"] = clock
        if clock["state"] != "倒计时中" or secs(clock["time"]) > 1200:
            problems.append(f"clock did not start: {clock}")
        await evaluate("document.getElementById('clock-plus').click()")
        await asyncio.sleep(0.2)
        plus = await clock_state()
        report["clock_after_plus"] = plus
        if not (50 <= secs(plus["time"]) - secs(clock["time"]) <= 70):
            problems.append(f"clock +1 while running wrong: {clock['time']} -> {plus['time']}")
        await evaluate("document.getElementById('clock-toggle').click()")
        await asyncio.sleep(0.2)
        paused = await clock_state()
        report["clock_paused"] = paused
        if paused["state"] != "已暂停" or paused["toggle"] != "开始":
            problems.append(f"clock pause failed: {paused}")
        await evaluate("document.getElementById('clock-toggle').click()")
        await asyncio.sleep(0.2)
        resumed = await clock_state()
        report["clock_resumed"] = resumed
        if resumed["state"] != "倒计时中":
            problems.append(f"clock resume failed: {resumed}")
        await evaluate("document.getElementById('clock-reset').click()")
        await asyncio.sleep(0.2)
        reset = await clock_state()
        report["clock_reset"] = reset
        if reset["time"] != "20:00" or reset["state"] != "未开始":
            problems.append(f"clock reset failed: {reset}")
        await evaluate("document.querySelector('[data-preset=\"900\"]').click()")
        await asyncio.sleep(0.2)
        preset = await clock_state()
        report["clock_preset15"] = preset
        if preset["time"] != "15:00" or preset["state"] != "倒计时中":
            problems.append(f"clock preset failed: {preset}")

        # ---- transition lock ----
        await evaluate("document.getElementById('btn-menu').click()")
        await asyncio.sleep(0.2)
        await evaluate("document.querySelector('#dlist [data-jump=\"1\"]').click()")
        await asyncio.sleep(0.6)
        await evaluate("document.getElementById('btn-next').click(); document.getElementById('btn-next').click();")
        await asyncio.sleep(1.3)
        lock = await evaluate("document.getElementById('where').textContent")
        report["double_click_pos"] = lock
        if lock != "第 02 / 13 首":
            problems.append(f"rapid double click should advance once, got {lock}")

        # ---- keyboard + swipe ----
        await evaluate("document.dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowRight', bubbles: true}))")
        await asyncio.sleep(1.2)
        report["after_key"] = await evaluate("document.getElementById('where').textContent")
        if report["after_key"] != "第 03 / 13 首":
            problems.append(f"keyboard advance failed: {report['after_key']}")

        # ---- narrow + desktop ----
        await viewport(360, 740, True)
        await asyncio.sleep(0.4)
        narrow = await evaluate(GEOM)
        report["narrow"] = narrow
        if narrow["overflow"] or narrow["offenders"]:
            problems.append(f"narrow overflow {narrow['scrollWidth']}>{narrow['vw']} {narrow['offenders']}")
        await shot("narrow-pos03")

        await viewport(1280, 900, False)
        await asyncio.sleep(0.4)
        desktop = await evaluate(GEOM)
        report["desktop"] = desktop
        if desktop["overflow"] or desktop["offenders"]:
            problems.append(f"desktop overflow {desktop['scrollWidth']}>{desktop['vw']} {desktop['offenders']}")
        await shot("desktop-pos03")

        # ---- reset ----
        await evaluate("document.getElementById('btn-menu').click()")
        await asyncio.sleep(0.2)
        await evaluate("document.getElementById('drawer-reset').click()")
        await asyncio.sleep(0.5)
        after_reset = await evaluate("(() => ({where: document.getElementById('where').textContent, rail: document.getElementById('rail-fill').style.width, start: document.getElementById('start') ? document.getElementById('start').textContent : null, stored: localStorage.getItem('%s')}))()" % KEY)
        report["after_reset"] = after_reset
        if after_reset["where"] != "开场" or after_reset["rail"] != "0%":
            problems.append(f"reset failed: {after_reset}")

        report["exceptions"] = exceptions
        if exceptions:
            problems.append(f"JS exceptions: {exceptions}")

        (HERE / "_check-result.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({
            "problems": problems,
            "cover_where": cover["where"],
            "titles_ok": titles == EXPECTED_TITLES,
            "cards": len(cards),
            "done": len(done),
            "encore": enc,
            "card_img": card_img,
            "persisted": persisted,
            "drawer_done": drawer["doneMarks"],
            "deep_all_open": all(deep["open"]),
            "dark": dark,
            "clock": [clock, plus, paused, report["clock_reset"], report["clock_preset15"]],
            "double_click": lock,
            "after_key": report["after_key"],
            "narrow": {k: narrow[k] for k in ("vw", "scrollWidth", "offenders")},
            "desktop": {k: desktop[k] for k in ("vw", "scrollWidth", "offenders")},
            "exceptions": exceptions,
        }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
