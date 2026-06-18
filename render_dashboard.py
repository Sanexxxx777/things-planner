#!/usr/bin/env python3
"""plan.json -> weekly_plan.html — интерактивный карандашно-пастельный дашборд.

АЙДЕНТИКА (соблюдать при любых правках):
  палитра : тёплая бумага #f4ead6 / графит #544f46 / пастель / охра-акцент #c98a3c
            (день/ночь — переключаемые CSS-переменные)
  шрифты  : Caveat (заголовки) + Neucha (текст), рукописные, кириллица
  формы   : дрожащие рамки «от руки», лёгкий наклон карточек, эскизные чекбоксы
  тон     : уютный карандашный скетчбук, лампово и плавно
  фон     : осмысленная сцена — небо сверху, стол в середине, земля снизу
Интерактив: drag&drop, вычёркивание, заметки, прогресс по дням, конфетти,
            день/ночь, печать/PDF, localStorage по неделе.
Без внешних зависимостей кроме веб-шрифтов Google Fonts.
"""
import json
import os
import re
import sys
import html
from datetime import date, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
PLAN_PATH = os.path.join(BASE, "plan.json")
OUT_PATH = os.path.join(BASE, "weekly_plan.html")

DAY_KEYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]
DAY_RU = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница"]
DAY_DOODLE = ["mug", "sun", "plant", "books", "star"]

TAG_COLORS = {
    "Работа":         ("#bcd6e7", "#345a72"),
    "Важное":         ("#f1c4bc", "#9a4034"),
    "Домашние дела":  ("#c5dab7", "#41603a"),
    "Канал":          ("#eed8a9", "#705325"),
}
PALETTE = [("#f1c4bc", "#9a4034"), ("#bcd6e7", "#345a72"), ("#c5dab7", "#41603a"),
           ("#eed8a9", "#705325"), ("#d7c7ec", "#4e3c73"), ("#f4cfde", "#8a3a5e")]

RADII = [
    "255px 15px 225px 15px/15px 225px 15px 255px",
    "15px 225px 15px 255px/255px 15px 225px 15px",
    "200px 20px 180px 22px/20px 200px 24px 180px",
]

DOODLES = {
    "sun": '<g fill="none" stroke="#c98a3c" stroke-width="2.4" stroke-linecap="round">'
           '<circle cx="50" cy="50" r="17" fill="#f6d9a8"/>'
           '<path d="M50 17V7 M50 93V83 M17 50H7 M93 50H83 M27 27L20 20 M73 27L80 20 M27 73L20 80 M73 73L80 80"/></g>',
    "cloud": '<path d="M28 66 Q12 66 12 52 Q12 39 27 41 Q31 26 49 29 Q63 22 69 39 Q86 39 86 54 Q86 66 72 66 Z" '
             'fill="#eef2f6" stroke="#9aa3ad" stroke-width="2.2" stroke-linejoin="round"/>',
    "mug": '<g fill="none" stroke="#8a8275" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
           '<path d="M28 42 L28 74 Q28 80 36 80 L60 80 Q68 80 68 74 L68 42 Z" fill="#f1c4bc"/>'
           '<path d="M68 50 Q82 50 82 60 Q82 70 68 68"/>'
           '<path d="M40 34 Q36 28 42 23 M52 34 Q48 28 54 23" stroke="#c2b5a0"/></g>',
    "plant": '<g fill="none" stroke="#41603a" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
             '<path d="M37 60 L63 60 L59 82 L41 82 Z" fill="#e3b89a" stroke="#8a6a4a"/>'
             '<path d="M50 60 Q47 42 38 34 Q50 38 50 54" fill="#c5dab7"/>'
             '<path d="M50 60 Q53 40 64 32 Q52 38 50 52" fill="#c5dab7"/>'
             '<path d="M50 60 L50 36" stroke="#41603a"/></g>',
    "star": '<path d="M50 16 L60 40 L86 42 L66 60 L73 86 L50 70 L27 86 L34 60 L14 42 L40 40 Z" '
            'fill="#f6d9a8" stroke="#c98a3c" stroke-width="2.2" stroke-linejoin="round"/>',
    "heart": '<path d="M50 80 Q20 58 20 40 Q20 26 34 26 Q45 26 50 38 Q55 26 66 26 Q80 26 80 40 Q80 58 50 80 Z" '
             'fill="#f1c4bc" stroke="#9a4034" stroke-width="2.2" stroke-linejoin="round"/>',
    "books": '<g stroke="#8a8275" stroke-width="2.2" stroke-linejoin="round">'
             '<rect x="24" y="58" width="52" height="14" rx="2" fill="#bcd6e7"/>'
             '<rect x="28" y="44" width="50" height="14" rx="2" fill="#c5dab7" transform="rotate(-3 53 51)"/>'
             '<rect x="26" y="30" width="48" height="14" rx="2" fill="#f1c4bc" transform="rotate(2 50 37)"/></g>',
    "moon": '<g stroke="#c98a3c" stroke-width="2.2" stroke-linecap="round" fill="none">'
            '<path d="M62 22 Q40 26 40 50 Q40 74 62 78 Q44 70 44 50 Q44 30 62 22 Z" fill="#f3e6c6"/></g>'
            '<path d="M72 34 l1.5 4 4 1.5 -4 1.5 -1.5 4 -1.5 -4 -4 -1.5 4 -1.5 Z" fill="#f6d9a8"/>',
    "lamp": '<g fill="none" stroke="#8a8275" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M32 84 L60 84 M46 84 L46 54 L32 44"/>'
            '<path d="M32 44 L24 30 Q38 22 52 30 L42 50 Q34 50 32 44 Z" fill="#f6d9a8" stroke="#c98a3c"/></g>'
            '<path d="M30 60 q-5 7 3 8 M40 64 q-4 6 3 7" fill="none" stroke="#e0b56a" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>',
    "bulb": '<g fill="none" stroke="#c98a3c" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M50 20 Q33 20 33 38 Q33 50 43 58 L43 66 L57 66 L57 58 Q67 50 67 38 Q67 20 50 20 Z" fill="#f6d9a8"/>'
            '<path d="M44 70 L56 70 M46 76 L54 76" stroke="#8a8275"/>'
            '<path d="M50 11 V5 M73 24 L79 20 M27 24 L21 20"/></g>',
    "flower": '<g stroke="#8a3a5e" stroke-width="2" stroke-linejoin="round" fill="#f4cfde">'
              '<ellipse cx="50" cy="26" rx="7" ry="11"/><ellipse cx="50" cy="54" rx="7" ry="11"/>'
              '<ellipse cx="36" cy="40" rx="11" ry="7"/><ellipse cx="64" cy="40" rx="11" ry="7"/></g>'
              '<circle cx="50" cy="40" r="8" fill="#f6d9a8" stroke="#c98a3c" stroke-width="2"/>'
              '<path d="M50 65 Q52 78 50 88" fill="none" stroke="#41603a" stroke-width="2" stroke-linecap="round"/>',
    "leaf": '<g fill="#c5dab7" stroke="#41603a" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M50 86 L50 28" fill="none"/>'
            '<path d="M50 62 Q36 58 33 46 Q47 48 50 58 Z"/><path d="M50 50 Q64 46 67 34 Q53 36 50 46 Z"/>'
            '<path d="M50 38 Q40 34 38 24 Q48 26 50 34 Z"/></g>',
    "plane": '<g stroke="#345a72" stroke-width="2" stroke-linejoin="round" fill="#bcd6e7">'
             '<path d="M18 34 L82 20 L52 76 L46 54 Z"/></g>'
             '<path d="M82 20 L46 54" fill="none" stroke="#345a72" stroke-width="2"/>',
    "pencil": '<g stroke="#8a8275" stroke-width="2" stroke-linejoin="round">'
              '<path d="M26 74 L62 38 L74 50 L38 86 L24 88 Z" fill="#eed8a9"/>'
              '<path d="M24 88 L31 78" fill="none"/>'
              '<path d="M62 38 L70 30 Q77 23 81 29 Q86 35 79 42 L74 50 Z" fill="#f1c4bc" stroke="#9a4034"/></g>',
    "bird": '<path d="M12 54 Q28 36 42 52 Q56 36 72 54" fill="none" stroke="#8a8275" stroke-width="2.6" stroke-linecap="round"/>',
    "grass": '<g fill="none" stroke="#5a7a4a" stroke-width="2.4" stroke-linecap="round">'
             '<path d="M14 88 Q16 62 24 50"/><path d="M28 88 Q28 60 36 46"/><path d="M42 88 Q40 64 48 52"/>'
             '<path d="M56 88 Q56 60 64 48"/><path d="M70 88 Q70 66 78 54"/></g>',
}
CONFETTI_NAMES = ["star", "heart", "flower", "leaf", "sun"]


def doodle(name, size, cls="", style=""):
    inner = DOODLES.get(name, "")
    return (f'<svg class="dl {cls}" viewBox="0 0 100 100" width="{size}" height="{size}" '
            f'style="{style}" aria-hidden="true">{inner}</svg>')


# сцена: (имя, top%, left%, size, rotate, opacity, delay, dur, kind)
SKY = [
    ("cloud", 2, 6, 210, -3, 0.18, 0, 13, "sway"),
    ("cloud", 7, 70, 240, 4, 0.16, 2, 15, "sway"),
    ("cloud", 15, 38, 170, -5, 0.14, 4, 12, "sway"),
    ("cloud", 4, 90, 160, 6, 0.15, 1, 14, "sway"),
    ("cloud", 19, 84, 150, 3, 0.13, 3, 16, "sway"),
    ("sun", 5, 30, 116, 8, 0.20, 0.5, 11, "float"),
    ("moon", 11, 92, 86, 12, 0.16, 1.5, 10, "float"),
    ("bird", 20, 58, 100, 0, 0.16, 0.8, 8, "float"),
    ("bird", 13, 22, 76, 0, 0.14, 2.4, 9, "float"),
    ("star", 16, 78, 54, -14, 0.20, 0.4, 5, "twinkle"),
    ("star", 22, 16, 44, 10, 0.18, 1.2, 6, "twinkle"),
    ("star", 9, 50, 40, 18, 0.16, 2.0, 5.5, "twinkle"),
    ("lamp", 34, 4, 80, -8, 0.13, 0.6, 10, "float"),
    ("pencil", 44, 95, 88, 20, 0.13, 1.1, 11, "float"),
    ("bulb", 30, 92, 66, -10, 0.13, 1.8, 9, "float"),
    ("books", 52, 3, 84, 6, 0.13, 2.6, 12, "float"),
    ("plane", 40, 72, 86, -6, 0.13, 0.2, 9, "float"),
    ("heart", 48, 88, 54, 14, 0.12, 3.0, 8, "float"),
    ("mug", 58, 46, 60, -8, 0.10, 1.6, 10, "float"),
    ("plant", 86, 7, 104, -4, 0.18, 0.3, 11, "float"),
    ("flower", 88, 90, 98, -6, 0.18, 1.4, 10, "float"),
    ("grass", 93, 28, 150, 0, 0.16, 0, 12, "sway"),
    ("grass", 94, 60, 160, 0, 0.16, 2, 13, "sway"),
    ("leaf", 82, 50, 72, 18, 0.14, 1.8, 9, "float"),
    ("flower", 84, 20, 76, 8, 0.15, 2.2, 10, "float"),
    ("plant", 90, 76, 88, 4, 0.16, 0.9, 11, "float"),
    ("leaf", 80, 82, 66, -20, 0.13, 3.1, 8, "float"),
]


def esc(s):
    return html.escape(str(s if s is not None else ""))


def tag_pair(tag):
    return TAG_COLORS.get(tag) or PALETTE[sum(ord(c) for c in tag) % len(PALETTE)]


def badge(tag):
    fill, ink = tag_pair(tag)
    return f'<span class="tag" style="--f:{fill};--i:{ink}">{esc(tag)}</span>'


CHECKBOX = ('<svg class="cb" viewBox="0 0 22 22" aria-hidden="true">'
            '<path class="cb-box" d="M3 4 Q2 11 4 18 Q11 20.5 18 17 Q20.5 10 17 3 Q10 1.5 3 4" '
            'fill="none" stroke="#8a8275" stroke-width="1.5" stroke-linecap="round"/>'
            '<path class="cb-check" d="M5 11 L9.5 15.5 L17 5.5" fill="none" stroke="#41603a" '
            'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def ring(day):
    return (f'<span class="prog" data-day="{day}">'
            f'<svg viewBox="0 0 36 36"><circle class="pr-track" cx="18" cy="18" r="15"/>'
            f'<circle class="pr-arc" cx="18" cy="18" r="15"/></svg>'
            f'<span class="pr-label">0/0</span></span>')


def task_row(t):
    tid = esc(t.get("id", ""))
    title = esc(t.get("title", "—"))
    tags = "".join(badge(x) for x in (t.get("tags") or []))
    dl = t.get("deadline")
    deadline = f'<span class="dl-tag">⚑ {esc(dl)}</span>' if dl and dl != "null" else ""
    reason = t.get("reason")
    reason_html = f'<div class="reason">{esc(reason)}</div>' if reason else ""
    meta = f'<div class="meta">{tags}{deadline}<span class="add-note" title="заметка">✎</span></div>'
    return (f'<div class="task" data-id="{tid}" draggable="true">{CHECKBOX}<div class="t-body">'
            f'<div class="t-title"><span class="tt">{title}</span></div>{meta}{reason_html}</div></div>')


def summary_items(summary):
    if isinstance(summary, list):
        return [str(x).strip() for x in summary if str(x).strip()]
    s = str(summary or "").strip()
    if not s:
        return []
    parts = re.split(r'\.\s+(?=[А-ЯA-Z])', s)
    return [p.strip().rstrip('.') for p in parts if p.strip()]


def chat_panel(mode, title, placeholder, chips):
    chip_html = "".join(
        f'<button class="chip" data-fill="{esc(fill)}">{esc(label)}</button>' for (label, fill) in chips
    )
    return (f'<div class="view view-{mode}"><div class="chat" data-mode="{mode}">'
            f'<div class="chat-top"><span class="chat-title">{esc(title)}</span>'
            f'<div class="chips">{chip_html}</div>'
            f'<button class="chat-clear" title="очистить">очистить</button></div>'
            f'<div class="chat-log"></div>'
            f'<div class="chat-input"><textarea placeholder="{esc(placeholder)}"></textarea>'
            f'<button class="send">отправить</button></div></div></div>')


CSS = r"""
  :root {
    --paper:#f4ead6; --ink:#544f46; --soft:#8a8275; --faint:#b3a999; --line:#cbbfa9; --accent:#c98a3c;
    --card:rgba(255,251,244,0.7); --sticky:#fbf3c9; --note-ink:#5a5346; --notebg:rgba(251,243,201,0.8);
    --glow:rgba(255,224,160,0.42); --grain:0.045; --shadow:rgba(120,90,40,0.12); --col-w:210px;
  }
  [data-theme="night"] {
    --paper:#322e46; --ink:#ece7da; --soft:#b3acc4; --faint:#7d7793; --line:#4a445f; --accent:#e6b15e;
    --card:rgba(58,52,80,0.62); --sticky:#514a36; --note-ink:#ece7da; --notebg:rgba(90,80,54,0.5);
    --glow:rgba(255,206,140,0.18); --grain:0.07; --shadow:rgba(0,0,0,0.30);
  }
  * { box-sizing:border-box; margin:0; padding:0; }
  body { background:var(--paper); color:var(--ink);
    font-family:"Neucha","Marker Felt","Comic Sans MS",cursive,sans-serif;
    padding:46px 36px; min-height:100vh; position:relative; overflow-x:hidden;
    transition:background .9s cubic-bezier(.4,0,.2,1), color .9s cubic-bezier(.4,0,.2,1); -webkit-print-color-adjust:exact; print-color-adjust:exact; }
  body::before { content:""; position:fixed; inset:0; pointer-events:none; z-index:0; transition:background .9s cubic-bezier(.4,0,.2,1);
    background:radial-gradient(120% 70% at 50% -8%, var(--glow), rgba(255,224,160,0) 55%); }
  .grain { position:fixed; inset:0; width:100%; height:100%; opacity:var(--grain); pointer-events:none; z-index:0; transition:opacity .9s ease; }
  .sky { position:absolute; inset:0; pointer-events:none; z-index:0; overflow:hidden; transition:transform .5s cubic-bezier(.2,.8,.2,1); }
  .sky-d { position:absolute; opacity:var(--o,0.14); will-change:transform; }
  .sky-d.enter { animation:runIn .85s cubic-bezier(.16,.9,.28,1) both; }
  .sky-d.exit-right { animation:runOut .55s cubic-bezier(.6,0,.9,.35) forwards; }
  .sky-d.poof { animation:poof .65s ease-out forwards; }
  .sky-d > .dl { display:block; transform:rotate(var(--r,0deg)); }
  .sky-d > .dl.float { animation:floaty var(--dur,10s) ease-in-out var(--dly,0s) infinite; }
  .sky-d > .dl.sway { animation:sway var(--dur,12s) ease-in-out var(--dly,0s) infinite; }
  .sky-d > .dl.twinkle { animation:twinkle var(--dur,6s) ease-in-out var(--dly,0s) infinite; }
  .wrap { max-width:1340px; margin:0 auto; position:relative; z-index:1; }

  .toolbar { position:fixed; top:18px; right:20px; z-index:6; display:flex; gap:10px; }
  .tbtn { font-family:"Caveat",cursive; font-size:18px; color:var(--ink); cursor:pointer;
    background:var(--card); border:1.6px solid var(--line); border-radius:200px 14px 180px 16px/14px 200px 16px 180px;
    padding:5px 14px; display:inline-flex; align-items:center; gap:7px; box-shadow:3px 5px 14px var(--shadow); transition:transform .2s; }
  .tbtn:hover { transform:translateY(-2px); }
  [data-theme="day"] .ic-sun, [data-theme="night"] .ic-moon { display:none; }
  .lamp-switch { background:none; border:none; cursor:pointer; padding:0; transition:transform .25s; }
  .lamp-switch:hover { transform:scale(1.06) rotate(-2deg); }
  .lamp-switch:active { transform:scale(0.97); }
  .flash { position:fixed; inset:0; z-index:50; pointer-events:none; background:var(--paper); opacity:0; }
  .flash.go { animation:blink .7s ease; }
  @keyframes blink { 0% { opacity:0; } 30% { opacity:0.5; } 100% { opacity:0; } }

  header { display:flex; align-items:flex-end; justify-content:space-between; gap:20px; margin-bottom:6px;
    animation:rise .8s cubic-bezier(.2,.8,.2,1) both; }
  .label { font-family:"Caveat",cursive; font-size:23px; color:var(--soft); letter-spacing:1px; }
  h1 { font-family:"Caveat",cursive; font-size:58px; font-weight:700; line-height:0.95; letter-spacing:0.5px; }
  .underline { width:240px; height:9px; margin-top:2px; }
  .totals { font-size:18px; color:var(--soft); margin-top:8px; } .totals b { color:var(--ink); }
  .hint { font-size:14px; color:var(--faint); margin:10px 0 0; }
  .desk { width:104px; height:104px; flex:none; }

  .summary { position:relative; background:var(--sticky); padding:20px 26px 14px; margin:24px 0 32px; max-width:820px;
    transform:rotate(-0.7deg); box-shadow:4px 9px 24px var(--shadow); border-radius:3px 3px 10px 5px;
    animation:rise .8s cubic-bezier(.2,.8,.2,1) .12s both; }
  .tape { position:absolute; top:-14px; left:50%; transform:translateX(-50%) rotate(-3deg);
    width:104px; height:28px; background:rgba(200,188,150,0.5); border:1px dashed rgba(120,110,80,0.35); }
  .sum { list-style:none; }
  .sum li { font-size:18px; line-height:1.4; color:var(--note-ink); display:flex; gap:10px; align-items:flex-start;
    padding:9px 2px; border-bottom:1px dashed rgba(150,135,90,0.4); }
  .sum li:last-child { border-bottom:none; }
  .sum li::before { content:""; flex:none; width:9px; height:9px; margin-top:8px; border-radius:50%;
    background:var(--accent); box-shadow:0 0 0 3px rgba(201,138,60,0.18); }

  .grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(var(--col-w,230px), 1fr)); gap:18px; align-items:start; }

  .day { position:relative; min-height:175px; transition:transform .35s ease, box-shadow .35s ease;
    border-radius:18px; box-shadow:5px 9px 22px var(--shadow); animation:rise .7s cubic-bezier(.2,.8,.2,1) both; animation-delay:var(--d); }
  .day:nth-child(odd) { transform:rotate(-0.6deg); } .day:nth-child(even) { transform:rotate(0.6deg); }
  .day:hover { transform:rotate(0deg) translateY(-4px); box-shadow:7px 14px 30px var(--shadow); }
  .frame { position:absolute; inset:0; border:2px solid var(--ink); filter:url(#pencil); pointer-events:none; }
  .day.today .frame { border-color:var(--accent); border-width:2.4px; }
  .content { position:relative; margin:4px; padding:14px 16px 16px; border-radius:14px; background:var(--card); transition:background .6s ease; }

  .day-head { display:flex; justify-content:space-between; align-items:center; }
  .dow { font-family:"Caveat",cursive; font-size:28px; font-weight:700; display:inline-flex; align-items:center; gap:7px; }
  .day-ico { flex:none; }
  .today .dow { position:relative; }
  .today .dow::after { content:""; position:absolute; left:30px; right:-4px; top:8px; bottom:2px; z-index:-1;
    background:linear-gradient(104deg,rgba(246,217,168,0) 0%,#f6d9a8 6%,#f6d9a8 95%,rgba(246,217,168,0) 100%);
    border-radius:7px; transform:rotate(-1deg); }
  .prog { position:relative; width:40px; height:40px; flex:none; display:inline-flex; align-items:center; justify-content:center; }
  .prog svg { width:40px; height:40px; transform:rotate(-90deg); filter:url(#pencil); }
  .pr-track { fill:none; stroke:var(--line); stroke-width:3; }
  .pr-arc { fill:none; stroke:var(--accent); stroke-width:3; stroke-linecap:round;
    stroke-dasharray:94.2; stroke-dashoffset:94.2; transition:stroke-dashoffset .5s cubic-bezier(.2,.8,.2,1); }
  .pr-label { position:absolute; font-family:"Caveat",cursive; font-size:14px; color:var(--soft); }
  .date { font-size:14px; color:var(--soft); margin:-2px 0 14px; }

  .tasks { display:flex; flex-direction:column; gap:13px; min-height:36px; border-radius:10px; transition:background .2s; }
  .tasks.zone-over, .uns-grid.zone-over { background:rgba(201,138,60,0.12); outline:2px dashed rgba(201,138,60,0.4); outline-offset:4px; }
  .task { display:flex; gap:9px; align-items:flex-start; cursor:grab; transition:transform .2s ease, opacity .25s; }
  .task:active { cursor:grabbing; } .task.dragging { opacity:0.35; } .task.done { opacity:0.55; }
  .cb { width:20px; height:20px; flex:none; margin-top:2px; cursor:pointer; }
  .cb-check { opacity:0; stroke-dasharray:26; stroke-dashoffset:26; transition:stroke-dashoffset .35s ease, opacity .2s; }
  .task.done .cb-check { opacity:1; stroke-dashoffset:0; }
  .t-body { flex:1; min-width:0; }
  .t-title { font-size:17px; line-height:1.3; position:relative; display:inline; }
  .t-title .tt { transition:color .3s; }
  .t-title::after { content:""; position:absolute; left:-1px; right:-1px; top:54%; height:2.4px; width:0;
    background:#a8463a; border-radius:2px; transform:rotate(-0.6deg); transition:width .4s cubic-bezier(.5,0,.2,1); }
  .task.done .t-title::after { width:calc(100% + 2px); }
  .task.done .t-title .tt { color:var(--soft); }
  .t-title[contenteditable="true"] { outline:1.5px dashed var(--accent); border-radius:5px; padding:1px 4px; cursor:text; display:block; }
  .t-title[contenteditable="true"]::after { display:none; }
  .meta { display:flex; flex-wrap:wrap; gap:6px; margin-top:6px; align-items:center; }
  .tag { font-size:13px; padding:1px 10px 2px; border-radius:9px 7px 10px 6px; color:var(--i); background:var(--f); }
  .dl-tag { font-size:13px; color:#cc6a5a; }
  .add-note { font-size:13px; color:var(--faint); cursor:pointer; opacity:0; transition:opacity .2s; user-select:none; }
  .task:hover .add-note { opacity:1; } .add-note:hover { color:var(--accent); }
  .note { font-size:14px; color:var(--note-ink); margin-top:6px; padding:5px 9px; background:var(--notebg);
    border-left:3px solid var(--accent); border-radius:0 7px 7px 0; cursor:text; }
  .note[contenteditable="true"]:focus { outline:none; box-shadow:0 0 0 1.5px var(--accent); }
  .reason { font-size:14px; color:var(--soft); margin-top:4px; }
  .empty { color:var(--faint); font-size:18px; font-family:"Caveat",cursive; }
  .add-task { font-family:"Caveat",cursive; font-size:18px; color:var(--faint); background:none; border:none;
    cursor:pointer; text-align:left; padding:4px 2px; margin-top:4px; } .add-task:hover { color:var(--accent); }

  .confetti { position:absolute; pointer-events:none; z-index:4; animation:pop 1.15s ease-out forwards; }

  .unscheduled { margin-top:38px; animation:rise .7s cubic-bezier(.2,.8,.2,1) .3s both; }
  .sec-label { font-family:"Caveat",cursive; font-size:25px; color:var(--soft); margin-bottom:16px; display:flex; align-items:center; gap:8px; }
  .uns-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(270px,1fr)); gap:15px; min-height:40px; border-radius:10px; }
  .unscheduled .task { padding:13px 16px; border:1.6px solid var(--line);
    border-radius:200px 18px 180px 20px/18px 200px 22px 180px; background:var(--card); box-shadow:3px 5px 14px var(--shadow); }

  footer { margin-top:40px; color:var(--faint); font-size:16px; font-family:"Caveat",cursive; display:flex; align-items:center; gap:8px; }

  /* режимы / зум / чат */
  .modes { display:flex; gap:3px; background:var(--card); border:1.6px solid var(--line); padding:4px;
    border-radius:200px 14px 180px 16px/14px 200px 16px 180px; box-shadow:3px 5px 14px var(--shadow); }
  .mode-btn { font-family:"Caveat",cursive; font-size:17px; color:var(--soft); background:none; border:none;
    cursor:pointer; padding:4px 13px; border-radius:10px; transition:all .2s; }
  .mode-btn.active { color:var(--ink); background:rgba(201,138,60,0.2); }
  .view, .studio { display:none; }
  .studio-tabs { display:none; }
  [data-space="planner"] .view-simple { display:block; }
  [data-space="studio"] .studio { display:block; }
  [data-space="studio"] .studio-tabs { display:flex; }
  [data-space="studio"] .zoomGrp { display:none; }
  [data-space="studio"][data-mode="creative"] .view-creative { display:block; }
  [data-space="studio"][data-mode="vibe"] .view-vibe { display:block; }
  .studio-head { max-width:900px; margin:0 auto 14px; font-size:14px; color:var(--faint); text-align:center;
    border:1px dashed var(--line); border-radius:10px; padding:8px 14px; background:var(--card); }
  [data-space="studio"] .planner-head { display:none; }
  .chat { max-width:900px; margin:6px auto 0; display:flex; flex-direction:column; height:calc(100vh - 250px); min-height:340px; }
  .chat-top { display:flex; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:12px; }
  .chat-title { font-family:"Caveat",cursive; font-size:26px; color:var(--ink); }
  .chips { display:flex; gap:6px; flex-wrap:wrap; }
  .chip { font-size:13px; color:var(--accent); background:var(--card); border:1.4px solid var(--line);
    border-radius:9px 7px 10px 6px; padding:3px 11px; cursor:pointer; }
  .chip:hover { border-color:var(--accent); }
  .chat-clear { margin-left:auto; font-family:"Caveat",cursive; font-size:15px; color:var(--faint); background:none; border:none; cursor:pointer; }
  .chat-log { flex:1; overflow-y:auto; display:flex; flex-direction:column; gap:14px; padding:16px;
    background:var(--card); border:1.6px solid var(--line); border-radius:18px; }
  .msg { max-width:84%; padding:10px 14px; border-radius:14px; font-size:15px; line-height:1.5; white-space:pre-wrap; word-wrap:break-word; }
  .msg.user { align-self:flex-end; background:var(--notebg); border:1px solid var(--line); }
  .msg.ai { align-self:flex-start; background:rgba(188,214,231,0.2); border:1px solid rgba(90,90,120,0.18); }
  .msg.think { color:var(--soft); font-style:italic; }
  .msg pre { background:rgba(40,40,60,0.07); border:1px solid var(--line); border-radius:8px; padding:9px 11px;
    overflow-x:auto; font-size:13px; margin:7px 0; font-family:"SF Mono",ui-monospace,monospace; white-space:pre; }
  [data-theme="night"] .msg pre { background:rgba(255,255,255,0.07); }
  .msg .copy { margin-top:7px; font-size:12px; color:var(--faint); background:none; border:none; cursor:pointer; padding:0; }
  .msg .copy:hover { color:var(--accent); }
  .chat-input { display:flex; gap:8px; margin-top:12px; }
  .chat-input textarea { flex:1; resize:none; height:54px; font-family:inherit; font-size:15px; color:var(--ink);
    background:var(--card); border:1.6px solid var(--line); border-radius:14px; padding:11px 14px; }
  .chat-input textarea:focus { outline:none; box-shadow:0 0 0 1.5px var(--accent); }
  .chat-input .send { font-family:"Caveat",cursive; font-size:18px; color:#fff; background:var(--accent);
    border:none; border-radius:14px; padding:0 24px; cursor:pointer; }
  .chat-input .send:disabled { opacity:0.5; cursor:default; }
  .chat-note { color:var(--faint); font-size:13px; text-align:center; margin-top:8px; }

  @keyframes rise { from { opacity:0; transform:translateY(18px); } to { opacity:1; } }
  @keyframes floaty { 0%,100% { transform:translateY(0) rotate(var(--r)); } 50% { transform:translateY(-14px) rotate(var(--r)); } }
  @keyframes sway { 0%,100% { transform:translateX(0) rotate(var(--r)); } 50% { transform:translateX(22px) rotate(calc(var(--r) + 1.5deg)); } }
  @keyframes twinkle { 0%,100% { transform:scale(1) rotate(var(--r)); } 50% { transform:scale(1.18) rotate(var(--r)); } }
  @keyframes runIn { from { transform:translateX(-130vw); } to { transform:translateX(0); } }
  @keyframes runOut { from { transform:translateX(0); } to { transform:translateX(130vw); } }
  @keyframes poof { 0% { transform:scale(1); opacity:var(--o); } 55% { transform:scale(1.5) translateY(-10px); opacity:calc(var(--o)*0.55); } 100% { transform:scale(2.2) translateY(-26px); opacity:0; } }
  @keyframes pop { 0% { opacity:0; transform:translateY(0) scale(0.3) rotate(0); } 18% { opacity:1; } 100% { opacity:0; transform:translateY(-78px) scale(1.05) rotate(150deg); } }
  @media (prefers-reduced-motion:reduce) { *, .sky-d { animation:none !important; } }
  @media print { .toolbar,.hint,.add-task,.add-note,.grain { display:none !important; } body { padding:14px; } .sky { opacity:0.55; } .day { box-shadow:none; } }
"""

JS_BODY = r"""
(function(){
  const KEY = window.__WEEK_KEY__ || "tp-default";
  const DAYS = ["monday","tuesday","wednesday","thursday","friday"];
  const C = 94.2;
  // В приложении Tauri — двусторонний синк с Things; в браузере — только localStorage.
  const TAURI = !!(window.__TAURI__ && window.__TAURI__.core);
  function tinvoke(cmd, args){ if(!TAURI) return; try{ window.__TAURI__.core.invoke(cmd, args).catch(e=>console.warn('things', cmd, e)); }catch(e){} }
  function syncWhen(t){ if(!TAURI || t.dataset.custom==='1') return; const z=t.closest('[data-zone]'); if(!z) return;
    const d=z.getAttribute('data-date'); if(d && /^\d{4}-\d{2}-\d{2}$/.test(d)) tinvoke('set_when', {id:t.dataset.id, when:d}); }
  function esc(s){ return (s||"").replace(/[&<>]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])); }
  function zones(){ return Array.from(document.querySelectorAll('[data-zone]')); }
  function uid(){ return 'c'+Math.random().toString(36).slice(2,8); }

  // ---------- тема день/ночь ----------
  const root=document.documentElement;
  function setIcon(){ /* CSS сам прячет иконку по data-theme */ }
  function toggleTheme(){
    const nx = root.getAttribute('data-theme')==='night' ? 'day' : 'night';
    const f=document.getElementById('flash');
    if(f && !matchMedia('(prefers-reduced-motion:reduce)').matches){ f.classList.remove('go'); void f.offsetWidth; f.classList.add('go'); }
    root.setAttribute('data-theme', nx);
    try{ localStorage.setItem('tp-theme', nx); }catch(e){}
    if(typeof swapScene==='function') swapScene();
  }
  document.getElementById('themeBtn').addEventListener('click', toggleTheme);
  const ls=document.getElementById('lampSwitch'); if(ls) ls.addEventListener('click', toggleTheme);
  document.getElementById('printBtn').addEventListener('click', ()=>window.print());

  // ---------- прогресс ----------
  function updateProgress(){
    DAYS.forEach(day=>{
      const z=document.querySelector('.tasks[data-zone="'+day+'"]'); if(!z) return;
      const all=z.querySelectorAll('.task').length, done=z.querySelectorAll('.task.done').length;
      const p=document.querySelector('.prog[data-day="'+day+'"]'); if(!p) return;
      const arc=p.querySelector('.pr-arc'), lab=p.querySelector('.pr-label');
      arc.style.strokeDashoffset = all ? (C*(1-done/all)).toFixed(1) : C;
      lab.textContent = done+'/'+all;
    });
  }

  // ---------- конфетти при закрытии дня ----------
  function confetti(dayEl){
    const names=Object.keys(window.__CONFETTI__||{});
    if(!names.length) return;
    for(let i=0;i<8;i++){
      const n=names[Math.floor(Math.random()*names.length)];
      const s=document.createElementNS('http://www.w3.org/2000/svg','svg');
      s.setAttribute('viewBox','0 0 100 100'); s.setAttribute('class','confetti');
      const sz=16+Math.random()*16; s.setAttribute('width',sz); s.setAttribute('height',sz);
      s.style.left=(12+Math.random()*70)+'%'; s.style.top=(20+Math.random()*30)+'%';
      s.style.animationDelay=(Math.random()*0.25).toFixed(2)+'s';
      s.innerHTML=window.__CONFETTI__[n];
      s.addEventListener('animationend',()=>s.remove());
      dayEl.appendChild(s);
    }
  }

  // ---------- состояние ----------
  function snapshot(){
    const data={};
    zones().forEach(z=>{ const day=z.getAttribute('data-zone');
      data[day]=Array.from(z.querySelectorAll('.task')).map(el=>({
        id: el.dataset.id || (el.dataset.id=uid()),
        title: (el.querySelector('.tt')?.innerText || el.querySelector('.t-title')?.innerText || '').trim(),
        note: (el.querySelector('.note')?.innerText || '').trim(),
        done: el.classList.contains('done'), custom: el.dataset.custom==='1'
      })); });
    return data;
  }
  let saveT;
  function save(){ clearTimeout(saveT); saveT=setTimeout(()=>{ try{ localStorage.setItem(KEY, JSON.stringify(snapshot())); }catch(e){} }, 250); }

  function addNote(task, focus){
    let n=task.querySelector('.note');
    if(!n){ n=document.createElement('div'); n.className='note'; n.contentEditable='true';
      task.querySelector('.t-body').appendChild(n); n.addEventListener('input', save);
      n.addEventListener('blur', ()=>{ if(!n.textContent.trim()) n.remove(); save(); }); }
    if(focus) n.focus(); return n;
  }
  function makeTask(item){
    const d=document.createElement('div'); d.className='task'+(item.done?' done':''); d.dataset.id=item.id||uid();
    d.dataset.custom='1'; d.draggable=true;
    d.innerHTML=CB_HTML+'<div class="t-body"><div class="t-title"><span class="tt">'+esc(item.title||'новая заметка')+
      '</span></div><div class="meta"><span class="add-note" title="заметка">✎</span></div></div>';
    wire(d); return d;
  }
  function editTitle(t){
    const tt=t.querySelector('.t-title'); if(!tt) return;
    tt.contentEditable='true'; t.draggable=false; tt.focus();
    const done=()=>{ tt.contentEditable='false'; t.draggable=true; tt.removeEventListener('blur',done); save(); };
    tt.addEventListener('blur', done);
  }

  let dragEl=null;
  function wire(t){
    t.addEventListener('dragstart', e=>{ dragEl=t; t.classList.add('dragging'); e.dataTransfer.effectAllowed='move'; });
    t.addEventListener('dragend', ()=>{ t.classList.remove('dragging'); dragEl=null;
      document.querySelectorAll('.zone-over').forEach(z=>z.classList.remove('zone-over')); updateProgress(); syncWhen(t); save(); });
    const cb=t.querySelector('.cb'); if(cb) cb.addEventListener('click', e=>{ e.stopPropagation();
      t.classList.toggle('done'); updateProgress(); save();
      if(t.dataset.custom!=='1') tinvoke('set_done', {id:t.dataset.id, done:t.classList.contains('done')});
      const z=t.closest('[data-zone]');
      if(z && DAYS.includes(z.getAttribute('data-zone'))){
        const all=z.querySelectorAll('.task').length, done=z.querySelectorAll('.task.done').length;
        if(all>0 && all===done) confetti(t.closest('.day'));
      }
    });
    t.addEventListener('dblclick', e=>{ if(!e.target.closest('.note')) editTitle(t); });
    const an=t.querySelector('.add-note'); if(an) an.addEventListener('click', e=>{ e.stopPropagation(); addNote(t, true); });
  }
  function afterEl(zone, y){
    const els=[...zone.querySelectorAll('.task:not(.dragging)')];
    return els.reduce((closest, child)=>{ const box=child.getBoundingClientRect(); const off=y-box.top-box.height/2;
      return (off<0 && off>closest.offset) ? {offset:off, element:child} : closest;
    }, {offset:-Infinity, element:null}).element;
  }
  function wireZone(z){
    z.addEventListener('dragover', e=>{ e.preventDefault(); if(!dragEl) return; z.classList.add('zone-over');
      const a=afterEl(z, e.clientY); if(a==null) z.appendChild(dragEl); else z.insertBefore(dragEl, a); });
    z.addEventListener('dragleave', e=>{ if(!z.contains(e.relatedTarget)) z.classList.remove('zone-over'); });
    z.addEventListener('drop', e=>{ e.preventDefault(); z.classList.remove('zone-over'); updateProgress(); save(); });
  }
  function load(){
    let saved; try{ saved=JSON.parse(localStorage.getItem(KEY)||'null'); }catch(e){ saved=null; }
    if(!saved) return;
    const byId={}; document.querySelectorAll('.task').forEach(el=>{ if(el.dataset.id) byId[el.dataset.id]=el; });
    Object.keys(saved).forEach(day=>{
      const zone=document.querySelector('[data-zone="'+day+'"]'); if(!zone) return;
      saved[day].forEach(item=>{
        let el=byId[item.id]; if(!el && item.custom) el=makeTask(item); if(!el) return;
        const empty=zone.querySelector('.empty'); if(empty) empty.remove();
        zone.appendChild(el);
        if(item.title){ const tt=el.querySelector('.tt'); if(tt) tt.innerText=item.title; }
        if(item.note) addNote(el,false).innerText=item.note;
        el.classList.toggle('done', !!item.done); delete byId[item.id];
      });
    });
  }

  document.querySelectorAll('.task').forEach(wire);
  zones().forEach(wireZone);
  document.querySelectorAll('.tasks').forEach(z=>{
    const b=document.createElement('button'); b.className='add-task'; b.textContent='+ заметка';
    b.addEventListener('click', ()=>{ const empty=z.querySelector('.empty'); if(empty) empty.remove();
      const t=makeTask({title:'', custom:true}); z.appendChild(t); editTitle(t); save(); });
    z.after(b);
  });
  load();
  updateProgress();

  // ---------- живой фон: дудлы вбегают слева, убегают вправо, иногда испаряются ----------
  const SVGNS='http://www.w3.org/2000/svg';
  const DOODLES=window.__DOODLES__||{};
  const ZONES=[
    {pool:['cloud','cloud','cloud','sun','moon','star','star','bird'], top:[1,21], size:[70,220], anim:['sway','float','twinkle'], count:8},
    {pool:['lamp','books','pencil','bulb','mug','plane','heart','star'], top:[28,60], size:[52,92], anim:['float'], count:6},
    {pool:['plant','flower','grass','leaf','flower','plant'], top:[78,94], size:[58,150], anim:['float','sway'], count:7}
  ];
  const rnd=(a,b)=>a+Math.random()*(b-a), pick=a=>a[Math.floor(Math.random()*a.length)];
  function buildSky(entering){
    const sky=document.querySelector('.sky'); if(!sky) return; sky.innerHTML='';
    ZONES.forEach(z=>{ for(let i=0;i<z.count;i++){ const name=pick(z.pool); if(!DOODLES[name]) continue;
      const w=document.createElement('div'); w.className='sky-d'+(entering?' enter':'');
      const sz=rnd(z.size[0],z.size[1]);
      w.style.top=rnd(z.top[0],z.top[1]).toFixed(1)+'%'; w.style.left=rnd(1,95).toFixed(1)+'%';
      w.style.setProperty('--o', rnd(0.10,0.20).toFixed(2));
      if(entering) w.style.animationDelay=rnd(0,0.45).toFixed(2)+'s';
      const s=document.createElementNS(SVGNS,'svg'); s.setAttribute('viewBox','0 0 100 100');
      s.setAttribute('width',sz.toFixed(0)); s.setAttribute('height',sz.toFixed(0));
      s.setAttribute('class','dl '+pick(z.anim)); s.setAttribute('aria-hidden','true');
      s.style.setProperty('--r', rnd(-18,18).toFixed(0)+'deg');
      s.style.setProperty('--dur', rnd(7,16).toFixed(1)+'s');
      s.style.setProperty('--dly', rnd(0,4).toFixed(1)+'s');
      s.innerHTML=DOODLES[name]; w.appendChild(s); sky.appendChild(w);
    }});
  }
  function swapScene(){
    const sky=document.querySelector('.sky'); if(!sky) return;
    if(matchMedia('(prefers-reduced-motion:reduce)').matches){ buildSky(false); return; }
    [...sky.children].forEach(w=>{ w.classList.remove('enter');
      if(Math.random()<0.28){ w.classList.add('poof'); }
      else { w.style.animationDelay=(Math.random()*0.18).toFixed(2)+'s'; w.classList.add('exit-right'); } });
    setTimeout(()=>buildSky(true), 680);
  }
  buildSky(false);
  const sky=document.querySelector('.sky');
  if(sky && !matchMedia('(prefers-reduced-motion:reduce)').matches){
    window.addEventListener('mousemove', e=>{ const x=(e.clientX/innerWidth-0.5), y=(e.clientY/innerHeight-0.5);
      sky.style.transform='translate('+(x*16).toFixed(1)+'px,'+(y*16).toFixed(1)+'px)'; }, {passive:true});
    setInterval(()=>{ if(!document.hidden) swapScene(); }, 34000);
  }

  // ---------- пространства (Планировщик / Студия) + под-режимы ----------
  const R=document.documentElement;
  function setSpace(sp){ R.setAttribute('data-space', sp);
    document.querySelectorAll('.mode-btn[data-space]').forEach(b=>b.classList.toggle('active', b.dataset.space===sp));
    try{ localStorage.setItem('tp-space', sp); }catch(e){} }
  function setMode(m){ R.setAttribute('data-mode', m);
    document.querySelectorAll('.mode-btn[data-mode]').forEach(b=>b.classList.toggle('active', b.dataset.mode===m));
    try{ localStorage.setItem('tp-mode', m); }catch(e){} }
  document.querySelectorAll('.mode-btn[data-space]').forEach(b=>b.addEventListener('click', ()=>setSpace(b.dataset.space)));
  document.querySelectorAll('.mode-btn[data-mode]').forEach(b=>b.addEventListener('click', ()=>setMode(b.dataset.mode)));
  setSpace(R.getAttribute('data-space') || 'planner');
  setMode(R.getAttribute('data-mode') || 'creative');

  // ---------- зум колонок ----------
  let colw=210; try{ colw=parseInt(localStorage.getItem('tp-zoom'))||210; }catch(e){}
  const gridEl=document.querySelector('.grid');
  function applyZoom(){ if(gridEl) gridEl.style.setProperty('--col-w', colw+'px'); }
  applyZoom();
  document.getElementById('zoomIn')?.addEventListener('click', ()=>{ colw=Math.min(360,colw+35); applyZoom(); try{localStorage.setItem('tp-zoom',colw);}catch(e){} });
  document.getElementById('zoomOut')?.addEventListener('click', ()=>{ colw=Math.max(190,colw-35); applyZoom(); try{localStorage.setItem('tp-zoom',colw);}catch(e){} });

  // ---------- чат (Творчество / Вайбкодинг) ----------
  const PERSONA={
    creative:"Ты — тёплый изобретательный творческий соавтор. Пиши живо и образно по-русски: фанфики, рассказы, идеи, диалоги. Поддерживай творческий поток, предлагай развороты сюжета, не морализируй.",
    vibe:"Ты — напарник по вайб-кодингу. Отвечай кратко и по делу, по-русски, с готовыми сниппетами и точными промптами для Claude Code. Используй markdown code-блоки (```) для кода."
  };
  const MODEL={creative:"opus", vibe:"sonnet"};
  function fmtMsg(t){ t=(t||"").replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
    return t.replace(/```(\w*)\n?([\s\S]*?)```/g,(m,l,c)=>'<pre>'+c.replace(/\n+$/,'')+'</pre>'); }
  function initChat(panel){
    const mode=panel.dataset.mode, log=panel.querySelector('.chat-log'),
          ta=panel.querySelector('textarea'), send=panel.querySelector('.send');
    const hkey='tp-chat-'+mode; let hist=[];
    try{ hist=JSON.parse(localStorage.getItem(hkey)||'[]'); }catch(e){}
    function bubble(role,text){ const d=document.createElement('div'); d.className='msg '+(role==='user'?'user':'ai');
      d.innerHTML=fmtMsg(text);
      if(role==='ai'){ const c=document.createElement('button'); c.className='copy'; c.textContent='копировать';
        c.onclick=()=>{ try{ navigator.clipboard.writeText(text); c.textContent='скопировано'; setTimeout(()=>c.textContent='копировать',1200);}catch(e){} }; d.appendChild(c); }
      return d; }
    function render(){ log.innerHTML=''; hist.forEach(m=>log.appendChild(bubble(m.role,m.text))); log.scrollTop=log.scrollHeight; }
    if(!TAURI){ send.disabled=true; const n=document.createElement('div'); n.className='chat-note';
      n.textContent='Чат с ИИ работает в приложении Sketchbook Planner (через твою подписку Claude)'; panel.querySelector('.chat-input').after(n); }
    panel.querySelectorAll('.chip').forEach(ch=>ch.addEventListener('click', ()=>{ ta.value=ch.dataset.fill; ta.focus(); }));
    panel.querySelector('.chat-clear').addEventListener('click', ()=>{ hist=[]; try{localStorage.removeItem(hkey);}catch(e){} render(); });
    async function go(){ const text=ta.value.trim(); if(!text||!TAURI||send.disabled) return; ta.value='';
      hist.push({role:'user',text}); render();
      const think=document.createElement('div'); think.className='msg ai think'; think.textContent='думает…';
      log.appendChild(think); log.scrollTop=log.scrollHeight; send.disabled=true;
      const transcript=hist.map(m=>(m.role==='user'?'Пользователь: ':'Ассистент: ')+m.text).join('\n\n');
      try{ const reply=await window.__TAURI__.core.invoke('ask_claude',{system:PERSONA[mode], prompt:transcript, model:MODEL[mode]});
        think.remove(); hist.push({role:'ai',text:reply}); try{localStorage.setItem(hkey,JSON.stringify(hist));}catch(e){} render();
      }catch(e){ think.remove(); hist.push({role:'ai',text:'⚠️ '+e}); render(); }
      finally{ send.disabled=false; }
    }
    send.addEventListener('click', go);
    ta.addEventListener('keydown', e=>{ if(e.key==='Enter'&&(e.metaKey||e.ctrlKey)){ e.preventDefault(); go(); } });
    render();
  }
  document.querySelectorAll('.chat').forEach(initChat);
})();
"""


def main():
    if not os.path.exists(PLAN_PATH):
        sys.exit(f"нет {PLAN_PATH}")
    with open(PLAN_PATH, encoding="utf-8") as f:
        plan = json.load(f)

    week_dates = plan.get("week_dates", {})
    days = plan.get("days", {})
    unscheduled = plan.get("unscheduled", []) or []
    summary = plan.get("summary", "")

    try:
        today_iso = date.today().isoformat()
    except Exception:
        today_iso = ""

    total = sum(len(days.get(k, []) or []) for k in DAY_KEYS)

    cols = ""
    for i, key in enumerate(DAY_KEYS):
        items = days.get(key, []) or []
        d_iso = week_dates.get(key, "")
        try:
            d_short = datetime.strptime(d_iso, "%Y-%m-%d").strftime("%d.%m") if d_iso else ""
        except Exception:
            d_short = d_iso
        is_today = d_iso == today_iso
        rows = "".join(task_row(t) for t in items) or '<div class="empty">~ свободно ~</div>'
        radius = RADII[i % len(RADII)]
        ico = doodle(DAY_DOODLE[i], 30, cls="day-ico")
        cols += f'''
        <div class="day{' today' if is_today else ''}" style="--d:{i * 0.1:.2f}s">
          <div class="frame" style="border-radius:{radius}"></div>
          <div class="content">
            <div class="day-head"><span class="dow">{ico}{DAY_RU[i]}</span>{ring(key)}</div>
            <div class="date">{d_short}</div>
            <div class="tasks" data-zone="{key}" data-date="{d_iso}">{rows}</div>
          </div>
        </div>'''

    uns_html = ""
    if unscheduled:
        uns_rows = "".join(task_row(t) for t in unscheduled)
        uns_html = (f'<section class="unscheduled"><div class="sec-label">{doodle("moon", 26)} '
                    f'не вошло в неделю · {len(unscheduled)}</div>'
                    f'<div class="uns-grid" data-zone="unscheduled">{uns_rows}</div></section>')

    week_of = week_dates.get("monday", "")
    week_to = week_dates.get("friday", "")
    try:
        range_str = (f"{datetime.strptime(week_of, '%Y-%m-%d').strftime('%d.%m')} — "
                     f"{datetime.strptime(week_to, '%Y-%m-%d').strftime('%d.%m.%Y')}") if week_of and week_to else ""
    except Exception:
        range_str = f"{week_of} — {week_to}"

    gen = plan.get("generated_at", "")
    s_items = summary_items(summary)
    summary_html = ""
    if s_items:
        lis = "".join(f"<li>{esc(x)}</li>" for x in s_items)
        summary_html = f'<div class="summary"><span class="tape"></span><ul class="sum">{lis}</ul></div>'

    sky_html = "".join(
        doodle(n, sz, cls=f"sky-d {kind} dl-{n}",
               style=f"top:{t}%;left:{l}%;--r:{r}deg;--o:{o};--dly:{dl}s;--dur:{dur}s")
        for (n, t, l, sz, r, o, dl, dur, kind) in SKY
    )

    toolbar = ('<div class="toolbar">'
               '<div class="modes" id="spaceSwitch">'
               '<button class="mode-btn" data-space="planner">Планировщик</button>'
               '<button class="mode-btn" data-space="studio">Студия</button>'
               '</div>'
               '<div class="modes studio-tabs">'
               '<button class="mode-btn" data-mode="creative">Творчество</button>'
               '<button class="mode-btn" data-mode="vibe">Вайбкодинг</button>'
               '</div>'
               '<div class="modes zoomGrp"><button class="mode-btn" id="zoomOut" title="уже колонки">–</button>'
               '<button class="mode-btn" id="zoomIn" title="шире колонки">+</button></div>'
               '<button class="tbtn" id="themeBtn" title="день/ночь">'
               + doodle("moon", 22, cls="ic-moon") + doodle("sun", 22, cls="ic-sun")
               + '<span class="ic-moon">вечер</span><span class="ic-sun">утро</span></button>'
               '<button class="tbtn" id="printBtn" title="печать / PDF">'
               + doodle("books", 22) + 'печать</button></div>')

    confetti_js = json.dumps({k: DOODLES[k] for k in CONFETTI_NAMES}, ensure_ascii=False)
    doodles_js = json.dumps(DOODLES, ensure_ascii=False)

    doc = (
        '<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>План недели · {esc(range_str)}</title>'
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Caveat:wght@500;700&family=Neucha&display=swap" rel="stylesheet">'
        '<script>(function(){var r=document.documentElement;try{var q=(location.search.match(/theme=(day|night)/)||[])[1];var t=q||localStorage.getItem("tp-theme");if(!t){var h=new Date().getHours();t=(h>=19||h<6)?"night":"day";}r.setAttribute("data-theme",t);var qs=(location.search.match(/space=(planner|studio)/)||[])[1];var qm=(location.search.match(/mode=(creative|vibe)/)||[])[1];r.setAttribute("data-space",qs||localStorage.getItem("tp-space")||"planner");r.setAttribute("data-mode",qm||localStorage.getItem("tp-mode")||"creative");}catch(e){r.setAttribute("data-theme","day");r.setAttribute("data-space","planner");r.setAttribute("data-mode","creative");}})();</script>'
        '<style>' + CSS + '</style></head><body>'
        '<svg class="grain"><filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch"/></filter><rect width="100%" height="100%" filter="url(#paper)"/></svg>'
        '<svg width="0" height="0" style="position:absolute"><defs>'
        '<filter id="pencil"><feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.4"/></filter>'
        '</defs></svg>'
        + toolbar
        + '<div class="flash" id="flash"></div>'
        + '<div class="sky"></div>'
        '<div class="wrap"><header><div class="planner-head">'
        '<div class="label">план недели</div>'
        f'<h1>{esc(range_str)}</h1>'
        '<svg class="underline" viewBox="0 0 240 9" preserveAspectRatio="none" aria-hidden="true">'
        '<path d="M2 5 Q62 1 120 5 Q182 9 238 4" fill="none" stroke="#c98a3c" stroke-width="2.4" stroke-linecap="round"/></svg>'
        f'<div class="totals">запланировано <b>{total}</b> · не вошло <b>{len(unscheduled)}</b> · рабочих дней <b>5</b></div>'
        '<div class="hint">перетаскивай задачи · клик по ☐ — выполнено · двойной клик — правка · ✎ — заметка</div>'
        '</div><button class="lamp-switch" id="lampSwitch" title="щёлкнуть выключателем">'
        + doodle("lamp", 104, cls="desk") + '</button></header>'
        + '<div class="view view-simple">'
        + summary_html
        + f'<div class="grid">{cols}</div>'
        + uns_html
        + '</div>'
        + '<div class="studio"><div class="studio-head">✦ ИИ-студия — отдельное пространство для текста и кода. Это не планировщик.</div>'
        + chat_panel("creative", "✦ Творческий соавтор", "Напиши, о чём пишем…",
                     [("Фанфик", "Напиши фанфик по теме: "), ("Рассказ", "Короткий рассказ про: "),
                      ("Брейншторм", "Накидай 10 идей про: "), ("Продолжи", "Продолжи текст:\n")])
        + chat_panel("vibe", "✦ Напарник по вайб-кодингу", "Опиши задачу или вставь код…",
                     [("Промпт для Claude Code", "Преврати идею в точный промпт для Claude Code:\n"),
                      ("Объясни код", "Объясни код:\n"), ("Ревью", "Сделай ревью и предложи улучшения:\n"),
                      ("Тесты", "Напиши тесты для:\n")])
        + '</div>'
        + '<footer>' + doodle("flower", 22) + ' Автор @Aleksandr_NFA</footer>'
        '</div>'
        f'<script>window.__WEEK_KEY__="tp-{esc(week_of)}";var CB_HTML={json.dumps(CHECKBOX)};window.__CONFETTI__={confetti_js};window.__DOODLES__={doodles_js};</script>'
        '<script>' + JS_BODY + '</script>'
        '</body></html>'
    )

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(doc)
    print(f"dashboard: {OUT_PATH}")


if __name__ == "__main__":
    main()
