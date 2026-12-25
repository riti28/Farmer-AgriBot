"""
The look of the AgriBot apps: big text, plain words, pictures to tap and a traffic light for the answer.
Made for farmers using a phone in bright sunlight.

The same file is in chatbot/ and in ipm/ (the IPM app also runs on its own). Keep both copies the same.
"""
import base64
from html import escape
import streamlit as st

NOTE = ("AgriBot is a computer helper, not an agronomist. It cannot promise a good yield. Before you sow, spray or "
        "spend money, talk to your Krishi Vigyan Kendra (KVK) or agriculture officer.")

# one colour for each check: leaf green, red soil, canal blue, monsoon violet
FIELDS = {"home": "#17603A", "pest": "#17603A", "soil": "#96391F", "water": "#0A5A9C", "weather": "#4F4796",
          "ask": "#17603A"}

CROP_NAMES = {"rice": "Rice (paddy)", "maize": "Maize", "cotton": "Cotton", "sugarcane": "Sugarcane",
              "ragi": "Ragi", "finger_millet": "Ragi"}
STAGE_NAMES = {"seedling": "Seedling", "vegetative": "Growing leaves", "flowering": "Flowering", "maturity": "Ripening",
               "initial": "Just sown", "development": "Growing leaves", "mid_season": "Flowering",
               "late_season": "Ripening"}

# ---------------- pictures (small SVG drawings) ----------------
GROUND = '<path d="M4 58h56" stroke="#96391F" stroke-width="5" stroke-linecap="round"/>'
RAGI = ('<path d="M32 60V34" stroke="#4E8B3A" stroke-width="4" stroke-linecap="round"/>'
        '<path d="M32 52c-9-1-14-6-16-13 9 0 14 5 16 13z" fill="#6BAA4B"/>'
        '<g fill="none" stroke="#A4502A" stroke-width="6" stroke-linecap="round">'
        '<path d="M32 34C28 26 18 24 12 14"/><path d="M32 34c-2-9-7-14-8-25"/><path d="M32 34V7"/>'
        '<path d="M32 34c2-9 7-14 8-25"/><path d="M32 34c4-8 14-10 20-20"/></g>')
PICTURES = {
    "rice": '<path d="M22 60C24 40 26 24 40 12" fill="none" stroke="#4E8B3A" stroke-width="4" stroke-linecap="round"/>'
            '<path d="M22 58C14 48 10 38 9 26c9 7 14 18 13 32z" fill="#6BAA4B"/>'
            '<g fill="#E3A81C"><ellipse cx="42" cy="11" rx="4" ry="7" transform="rotate(60 42 11)"/>'
            '<ellipse cx="51" cy="18" rx="4" ry="7" transform="rotate(20 51 18)"/>'
            '<ellipse cx="41" cy="21" rx="4" ry="7" transform="rotate(35 41 21)"/>'
            '<ellipse cx="54" cy="31" rx="4" ry="7"/><ellipse cx="43" cy="33" rx="4" ry="7" transform="rotate(10 43 33)"/>'
            '<ellipse cx="53" cy="45" rx="4" ry="7" transform="rotate(-10 53 45)"/>'
            '<ellipse cx="42" cy="46" rx="4" ry="7"/></g>',
    "maize": '<path d="M32 4c10 6 13 18 11 32l-4 18H25l-4-18C19 22 22 10 32 4z" fill="#F4BC1C"/>'
             '<g stroke="#C98A0B" stroke-width="2"><path d="M27 10v42M32 5v48M37 10v42"/>'
             '<path d="M22 20h20M21 28h22M21 36h22M23 44h18"/></g>'
             '<path d="M32 61C18 58 12 46 13 28c10 6 17 18 19 33z" fill="#4E8B3A"/>'
             '<path d="M32 61c14-3 20-15 19-33-10 6-17 18-19 33z" fill="#6BAA4B"/>',
    "cotton": '<path d="M32 61V44" stroke="#7A5230" stroke-width="4" stroke-linecap="round"/>'
              '<g fill="#FFFFFF" stroke="#8FA3B0" stroke-width="2.5"><circle cx="21" cy="29" r="12"/>'
              '<circle cx="43" cy="29" r="12"/><circle cx="32" cy="18" r="12"/><circle cx="32" cy="34" r="12"/></g>'
              '<path d="M32 50c-10 0-17-5-20-13 8 0 15 3 20 13zM32 50c10 0 17-5 20-13-8 0-15 3-20 13z" fill="#7A5230"/>',
    "sugarcane": '<path d="M20 22C14 12 8 10 3 11c4 8 9 11 17 11zM32 14c0-6 6-11 14-11-1 7-6 11-14 11zM44 22c4-8 10-11 17-10-3 8-9 11-17 10z" fill="#6BAA4B"/>'
                 '<g stroke-width="8" stroke-linecap="butt"><path d="M20 20v41" stroke="#8E5A86"/>'
                 '<path d="M32 12v49" stroke="#7D9B3C"/><path d="M44 20v41" stroke="#8E5A86"/></g>'
                 '<g stroke="#F3E9C8" stroke-width="2.5"><path d="M16 31h8M16 43h8M16 54h8M28 24h8M28 36h8M28 48h8M40 31h8M40 43h8M40 54h8"/></g>',
    "ragi": RAGI, "finger_millet": RAGI,
    "seedling": GROUND + '<path d="M32 56V38" stroke="#4E8B3A" stroke-width="4" stroke-linecap="round"/>'
                '<path d="M32 40c-10 0-15-5-16-13 9 0 15 4 16 13zM32 40c10 0 15-5 16-13-9 0-15 4-16 13z" fill="#6BAA4B"/>',
    "vegetative": GROUND + '<path d="M32 56V12" stroke="#4E8B3A" stroke-width="4" stroke-linecap="round"/>'
                  '<path d="M32 26C21 26 15 19 14 10c10 0 17 6 18 16zM32 26c11 0 17-7 18-16-10 0-17 6-18 16z" fill="#6BAA4B"/>'
                  '<path d="M32 47C19 47 11 40 10 30c12 0 20 6 22 17zM32 47c13 0 21-7 22-17-12 0-20 6-22 17z" fill="#4E8B3A"/>',
    "flowering": GROUND + '<path d="M32 56V24" stroke="#4E8B3A" stroke-width="4" stroke-linecap="round"/>'
                 '<path d="M32 49C20 49 13 43 12 34c11 0 18 5 20 15zM32 49c12 0 19-6 20-15-11 0-18 5-20 15z" fill="#6BAA4B"/>'
                 '<g fill="#F4BC1C"><circle cx="32" cy="8" r="6"/><circle cx="41" cy="14" r="6"/><circle cx="38" cy="24" r="6"/>'
                 '<circle cx="26" cy="24" r="6"/><circle cx="23" cy="14" r="6"/></g><circle cx="32" cy="17" r="5" fill="#A4502A"/>',
    "maturity": GROUND + '<g fill="none" stroke="#C98A0B" stroke-width="4" stroke-linecap="round">'
                '<path d="M20 56C20 36 20 24 12 14"/><path d="M32 56V10"/><path d="M44 56c0-20 0-32 8-42"/></g>'
                '<g fill="#F4BC1C" stroke="#C98A0B" stroke-width="1.5"><ellipse cx="12" cy="17" rx="6" ry="10" transform="rotate(-25 12 17)"/>'
                '<ellipse cx="32" cy="13" rx="6" ry="10"/><ellipse cx="52" cy="17" rx="6" ry="10" transform="rotate(25 52 17)"/></g>',
    "pest": '<path d="M5 57C3 28 22 7 59 6c1 9-1 17-4 24-5-3-9-1-9 4 0 3 2 5 4 6-4 5-9 9-14 11-1-5-5-7-9-5-3 2-4 5-3 8-6 1-12 0-19 3z" fill="#6BAA4B"/>'
            '<path d="M6 57C18 40 32 26 52 13" fill="none" stroke="#4E8B3A" stroke-width="3" stroke-linecap="round"/>'
            '<g fill="#8A5A2B" stroke="#14261A" stroke-width="2"><circle cx="13" cy="37" r="7"/><circle cx="21" cy="28" r="8"/>'
            '<circle cx="31" cy="24" r="8"/><circle cx="41" cy="27" r="8"/></g><circle cx="50" cy="33" r="8.5" fill="#D8362B" stroke="#14261A" stroke-width="2"/>'
            '<g fill="#14261A"><circle cx="50" cy="32" r="2"/><circle cx="55" cy="34" r="2"/></g>'
            '<path d="M49 25l1-7M55 27l4-6" stroke="#14261A" stroke-width="2.5" stroke-linecap="round"/>',
    "soil": '<path d="M4 36h56v10H4z" fill="#C2582F"/><path d="M4 45h56v9a6 6 0 0 1-6 6H10a6 6 0 0 1-6-6z" fill="#7A2D18"/>'
            '<g fill="#F0C9A8"><circle cx="16" cy="52" r="2.5"/><circle cx="33" cy="54" r="2"/><circle cx="48" cy="51" r="2.5"/></g>'
            '<path d="M32 37V19" stroke="#4E8B3A" stroke-width="4" stroke-linecap="round"/>'
            '<path d="M32 22C21 22 15 16 14 6c11 0 17 6 18 16zM32 22c11 0 17-6 18-16-11 0-17 6-18 16z" fill="#6BAA4B"/>',
    "water": '<path d="M32 4c11 15 19 24 19 36a19 19 0 0 1-38 0C13 28 21 19 32 4z" fill="#2C8AD6"/>'
             '<path d="M22 40a10 10 0 0 0 9 10" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/>',
    "weather": '<circle cx="24" cy="20" r="11" fill="#F4BC1C"/><g stroke="#F4BC1C" stroke-width="4" stroke-linecap="round">'
               '<path d="M24 2v2M8 8l2 2M4 22h2M40 6l-2 2"/></g>'
               '<path d="M20 46a11 11 0 0 1 1-22 15 15 0 0 1 28 3 10 10 0 0 1 0 19z" fill="#A9B9CC"/>'
               '<g stroke="#2C8AD6" stroke-width="4" stroke-linecap="round"><path d="M23 52l-2 7M35 52l-2 7M47 52l-2 7"/></g>',
    "ask": '<path d="M10 8h44a6 6 0 0 1 6 6v26a6 6 0 0 1-6 6H32L18 59V46h-8a6 6 0 0 1-6-6V14a6 6 0 0 1 6-6z" fill="#F4BC1C"/>'
           '<g fill="#14261A"><circle cx="19" cy="27" r="4"/><circle cx="32" cy="27" r="4"/><circle cx="45" cy="27" r="4"/></g>',
}
# the water module has its own names for the same four stages
PICTURES.update(initial=PICTURES["seedling"], development=PICTURES["vegetative"], mid_season=PICTURES["flowering"],
                late_season=PICTURES["maturity"])


def data_uri(drawing, view_box="0 0 64 64", extra=""):
    text = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}" {extra}>{drawing}</svg>'
    return "data:image/svg+xml;base64," + base64.b64encode(text.encode()).decode()


def picture(name):
    return f'<img src="{data_uri(PICTURES[name])}" alt="">'


def picture_url(name):
    """The picture as a CSS url(...)."""
    return f"url({data_uri(PICTURES[name])})"


# crop rows running to the horizon, drawn behind every page title
ROWS = "".join(f'<path d="M210 0L{x} 120"/>' for x in range(-260, 700, 60))
FURROWS = data_uri(f'<g stroke="#fff" stroke-width="7" opacity=".13">{ROWS}</g>', "0 0 420 120",
                   'preserveAspectRatio="xMaxYMid slice"')

CSS = """
:root { --ink:#14261A; --line:#B9C8B4; --turmeric:#FFC629; --field:FIELD_COLOUR; --rows:url(FURROWS_PICTURE); }
.stMainBlockContainer, .block-container { max-width:820px; padding:4.6rem 1rem 3rem; }
.stApp p, .stApp label, .stApp li { line-height:1.5; }
[data-testid=stCaptionContainer], [data-testid=stCaptionContainer] p { color:#40523F !important; opacity:1 !important; font-size:1rem; }

/* page title */
.farm-head { background:var(--field) var(--rows) center/cover no-repeat; color:#fff; border-radius:18px;
  padding:1.3rem 1.4rem 1.2rem; display:flex; gap:1.1rem; align-items:center; }
.farm-head .pic { flex:0 0 4.6rem; height:4.6rem; background:#fff; border-radius:50%; padding:.85rem; box-sizing:border-box; }
.farm-head .pic img { display:block; width:100%; height:100%; }
.farm-title { font-family:'Baloo Tamma 2', sans-serif; font-weight:700; font-size:2.3rem; line-height:1.05; margin:0; color:#fff; }
.farm-question { font-size:1.15rem; line-height:1.35; margin:.2rem 0 0; color:#fff; }

/* numbered steps */
.farm-step { display:flex; align-items:center; gap:.65rem; margin:.7rem 0 0; font-family:'Baloo Tamma 2', sans-serif;
  font-weight:600; font-size:1.4rem; line-height:1.2; color:var(--ink); }
.farm-step b { flex:0 0 2.1rem; height:2.1rem; border-radius:50%; background:var(--field); color:#fff; font-weight:700;
  font-size:1.2rem; display:grid; place-items:center; }

/* choices to tap */
.stRadio { width:100%; }
.stRadio [role=radiogroup] { display:grid; grid-template-columns:repeat(auto-fit, minmax(15rem, 1fr)); gap:.6rem; width:100%; align-items:stretch; }
.stRadio [role=radiogroup] > div { height:100%; }
.stRadio [data-testid=stRadioOption] { display:flex; width:100%; height:100%; margin:0; padding:.75rem .9rem; min-height:3.4rem; box-sizing:border-box;
  align-items:center; background:#fff; border:2px solid var(--line); border-radius:12px; cursor:pointer; }
.stRadio [data-testid=stRadioOption]:hover { border-color:var(--field); }
.stRadio [data-testid=stRadioOption][data-selected=true] { border-color:var(--field); box-shadow:inset 0 0 0 2px var(--field);
  background:color-mix(in srgb, var(--field) 9%, #fff); }
.stRadio [data-testid=stRadioOption][data-selected=true] > div > div:first-child { background:var(--field); }
.stRadio [data-testid=stRadioOption]:has(input:focus-visible) { outline:3px solid var(--ink); outline-offset:2px; }
.stRadio [data-testid=stRadioOption] p { font-size:1.08rem; font-weight:600; color:var(--ink); }

/* main button */
.stButton button, .stFormSubmitButton button { min-height:3.2rem; border-radius:12px; border:2px solid var(--line); }
.stButton button p, .stFormSubmitButton button p { font-size:1.05rem; font-weight:600; }
.stButton button[kind=primary], .stFormSubmitButton button[kind=primaryFormSubmit] { width:100%; min-height:4rem; margin-top:.6rem;
  background:var(--turmeric); border:0; border-bottom:5px solid #C98A0B; color:var(--ink); }
.stButton button[kind=primary]:hover, .stFormSubmitButton button[kind=primaryFormSubmit]:hover { background:#FFD459; color:var(--ink); }
.stButton button[kind=primary]:active, .stFormSubmitButton button[kind=primaryFormSubmit]:active { border-bottom-width:1px; color:var(--ink); }
.stButton button[kind=primary] p, .stFormSubmitButton button[kind=primaryFormSubmit] p { font-family:'Baloo Tamma 2', sans-serif;
  font-size:1.4rem; font-weight:700; color:var(--ink); }
.stButton button:focus-visible, .stFormSubmitButton button:focus-visible { outline:3px solid var(--ink); outline-offset:2px; }

/* boxes to fill in */
.stSelectbox [role=group] { min-height:3.2rem; border:2px solid var(--line); border-radius:12px; background:#fff; }
.stNumberInput [data-testid=stNumberInputContainer] { min-height:3.2rem; border:2px solid var(--line); border-radius:12px; background:#fff; }
.stNumberInput input { background:#fff; font-size:1.1rem; min-height:3rem; }

/* latitude and longitude stay side by side on a phone */
.st-key-i_place { display:grid !important; grid-template-columns:1fr 1fr; gap:.6rem; }
.st-key-i_place > div, .st-key-i_place .stNumberInput { width:100% !important; min-width:0; }

/* tabs */
.stTabs [role=tablist] { gap:.5rem; }
.stTabs [data-testid=stTab] { flex:1; display:flex; justify-content:center; align-items:center; min-height:3.3rem; padding:0 .6rem;
  border-radius:12px 12px 0 0; background:#EEF4EA; }
.stTabs [data-testid=stTab] p { font-size:1.12rem; font-weight:600; color:var(--ink); }
.stTabs [data-testid=stTab][aria-selected=true] { background:var(--field); }
.stTabs [data-testid=stTab][aria-selected=true] p { color:#fff; }

/* the answer: a traffic light */
.signal { display:flex; gap:1.2rem; align-items:center; border-radius:18px; padding:1.2rem 1.3rem; margin-top:.6rem; }
.signal.low { background:#1B7A3D; color:#fff; } .signal.medium { background:#FFB21A; color:var(--ink); }
.signal.high { background:#C4261D; color:#fff; }
.lamps { flex:0 0 auto; display:grid; gap:.45rem; padding:.55rem; border-radius:2rem; background:#14261A; }
.lamps i { display:block; width:2.1rem; height:2.1rem; border-radius:50%; background:#3B4A3F; }
.high .lamps i:nth-child(1) { background:#FF5A4D; box-shadow:0 0 0 3px #fff; }
.medium .lamps i:nth-child(2) { background:#FFC629; box-shadow:0 0 0 3px #fff; }
.low .lamps i:nth-child(3) { background:#4FD97F; box-shadow:0 0 0 3px #fff; }
.signal p { margin:0; } .signal .what { font-size:1.05rem; font-weight:600; }
.signal .word { font-family:'Baloo Tamma 2', sans-serif; font-weight:700; font-size:2.7rem; line-height:1.1; }
.signal .todo { font-size:1.12rem; margin-top:.2rem; }

/* list of crops or facts */
.farm-list { list-style:none; margin:0 !important; padding:0 !important; border-top:2px solid #DDE6D9; }
.farm-list li { display:flex; align-items:center; gap:.9rem; margin:0 !important; padding:.7rem .2rem !important; border-bottom:2px solid #DDE6D9; font-size:1.08rem; }
.farm-list img { flex:0 0 2.6rem; height:2.6rem; }
.farm-list .grow { flex:1; } .farm-list strong { font-weight:700; } .farm-list small { display:block; font-size:.95rem; color:#40523F; }
.chip { padding:.25rem .8rem; border-radius:2rem; font-weight:700; font-size:1rem; white-space:nowrap; }
.chip.low { background:#1B7A3D; color:#fff; } .chip.medium { background:#FFB21A; color:var(--ink); } .chip.high { background:#C4261D; color:#fff; }
.farm-note { background:#FFF4CC; border-left:7px solid var(--turmeric); border-radius:6px; padding:.8rem 1rem; margin:1.2rem 0 0;
  color:var(--ink); font-size:1rem; }
.stExpander details { border:2px solid #DDE6D9; border-radius:12px; } .stExpander summary { min-height:3rem; }
.stExpander summary p { font-size:1.05rem; font-weight:600; }

/* front page and the menu of the main app */
[class*=st-key-tile_] { position:relative; background:#fff; border:2px solid var(--line); border-left:12px solid var(--tile);
  border-radius:14px; padding:1rem 1.1rem; gap:.4rem; }
[class*=st-key-tile_]:hover, [class*=st-key-tile_]:focus-within { border-color:var(--tile); background:color-mix(in srgb, var(--tile) 7%, #fff); }
[class*=st-key-tile_] div { position:static; }
.tile { display:flex; gap:1rem; align-items:center; } .tile img { flex:0 0 4rem; height:4rem; }
.tile h2 { font-family:'Baloo Tamma 2', sans-serif; font-weight:700; font-size:1.6rem; line-height:1.1; margin:0; padding:0; color:var(--tile); }
.tile p { margin:.1rem 0 0; font-size:1.08rem; line-height:1.35; color:var(--ink); }
[class*=st-key-tile_] a { background:var(--tile) !important; border-radius:10px; min-height:3rem; justify-content:center; }
[class*=st-key-tile_] a p { color:#fff !important; font-weight:700; font-size:1.08rem; }
[class*=st-key-tile_] a::after { content:""; position:absolute; inset:0; }
[class*=st-key-tile_] a:focus-visible { outline:3px solid var(--ink); outline-offset:2px; }
.st-key-to_top { position:absolute; }
.st-key-farm_menu { display:grid !important; grid-template-columns:repeat(6, 1fr); gap:.4rem; }
.st-key-farm_menu > div, .st-key-farm_menu .stPageLink, .st-key-farm_menu .stPageLink > div { width:100% !important; min-width:0; }
.st-key-farm_menu a { flex-direction:column; justify-content:center; gap:.15rem; padding:.45rem .1rem; min-height:3.9rem;
  background:#EEF4EA; border-radius:10px; }
.st-key-farm_menu a p { font-size:.98rem; font-weight:600; color:var(--ink); }
.st-key-farm_menu a::before { content:""; width:1.7rem; height:1.7rem; background:var(--pic) center/contain no-repeat; }

@media (max-width:640px) {
  .stMainBlockContainer, .block-container { padding:4.3rem .8rem 3rem; }
  .farm-head { padding:1rem; gap:.8rem; } .farm-head .pic { flex-basis:3.6rem; height:3.6rem; padding:.65rem; }
  .farm-title { font-size:1.85rem; } .farm-question { font-size:1.05rem; }
  .signal { padding:1rem; gap:.9rem; } .signal .word { font-size:2.2rem; } .lamps i { width:1.7rem; height:1.7rem; }
  .st-key-farm_menu { gap:.25rem; } .st-key-farm_menu a p { font-size:.78rem; }
}
"""


def style(field="home"):
    """Colours, sizes and buttons. Call once at the top of each page."""
    st.html(f"<style>{CSS.replace('FIELD_COLOUR', FIELDS[field]).replace('FURROWS_PICTURE', FURROWS)}</style>")


def header(field, title, question):
    st.html(f'<div class="farm-head"><div class="pic">{picture("rice" if field == "home" else field)}</div>'
            f'<div><h1 class="farm-title">{escape(title)}</h1><p class="farm-question">{escape(question)}</p></div></div>')


def step(number, text):
    st.html(f'<div class="farm-step" role="heading" aria-level="2"><b>{number}</b>{escape(text)}</div>')


def picture_choice(label, options, names, key, index=0):
    """Choices with a picture above each name. Returns the chosen option."""
    options = list(options)
    group = f".st-key-{key} [role=radiogroup]"
    tile = f"{group} [data-testid=stRadioOption]"
    pictures = "".join(f"{group} > div:nth-child({i}) > label::before {{ background-image:{picture_url(o)}; }}"
                       for i, o in enumerate(options, start=1))
    st.html(f"""<style>
{group} {{ grid-template-columns:repeat({len(options)}, 1fr); }}
{tile} {{ flex-direction:column; justify-content:flex-start; padding:.7rem .3rem .6rem; gap:.35rem; text-align:center; }}
{tile}::before {{ content:""; width:3.4rem; height:3.4rem; background:center/contain no-repeat; }}
{tile} > div > div:first-child {{ display:none; }}
@media (max-width:640px) {{ {group} {{ grid-template-columns:repeat({3 if len(options) > 4 else 2}, 1fr); }} }}
{pictures}</style>""")
    return st.radio(label, options, index=index, format_func=lambda o: names[o], key=key, horizontal=True,
                    label_visibility="collapsed", width="stretch")


def signal(level, what, word, todo):
    """The answer as a traffic light. level: "low" (green), "medium" (orange) or "high" (red)."""
    st.html(f'<div class="signal {level}" role="status"><div class="lamps" aria-hidden="true"><i></i><i></i><i></i></div>'
            f'<div><p class="what">{escape(what)}</p><p class="word">{escape(word)}</p>'
            f'<p class="todo">{escape(todo)}</p></div></div>')


def farm_list(rows):
    """rows of (picture name or None, title, small text, chip level or None, chip text)."""
    items = ""
    for name, title, small, level, chip in rows:
        items += (f'<li>{picture(name) if name else ""}<div class="grow"><strong>{escape(title)}</strong>'
                  f'<small>{escape(small)}</small></div>'
                  + (f'<span class="chip {level}">{escape(chip)}</span>' if level else "") + "</li>")
    st.html(f'<ul class="farm-list">{items}</ul>')


def note():
    st.html(f'<p class="farm-note">{escape(NOTE)}</p>')


def draw_tips(tips):
    """Advice from the notes, each with a link to where it comes from."""
    if not tips:
        return
    st.subheader("What you can do")
    for i, tip in enumerate(tips):
        title = f"{tip['pest']}: {tip['title']}" if "pest" in tip and tip["pest"] not in tip["title"] else tip["title"]
        with st.expander(title, expanded=i == 0):
            st.markdown(f"{tip['text']}  \nFrom: [{tip['org']}]({tip['url']})")


def draw_chat(answer, examples, box_text):
    """The question page: history, questions to tap, and the box to type in. answer(question) -> dict from rag.py."""
    if "chat" not in st.session_state:
        st.session_state.chat = []  # list of (role, text) pairs
    clicked = typed = None
    if not st.session_state.chat:
        st.markdown("**Type your question, or tap one below.**")
        typed = st.container().chat_input(box_text, key="question")   # in a container = part of the page, not stuck to the bottom
        for i, example in enumerate(examples):
            if st.button(example, key=f"example_{i}", width="stretch"):
                clicked = example
    for role, text in st.session_state.chat:
        st.chat_message(role, avatar="🧑‍🌾" if role == "user" else "🌾").markdown(text)

    # "Not in my documents" -> show 3 closest topics as buttons; a click asks that topic
    for i, topic in enumerate(st.session_state.get("suggestions", [])):
        if st.button(topic, key=f"suggestion_{len(st.session_state.chat)}_{i}", icon="🔎", width="stretch"):
            clicked = topic

    if st.session_state.chat:
        typed = st.container().chat_input(box_text, key="question")
    question = typed or clicked
    if question:
        with st.spinner("Looking in our farming notes..."):
            result = answer(question)
        text = result["text"]
        if result["sources"]:
            text += "\n\n**Where this comes from:**  \n" + "  \n".join(  # "  \n" = line break
                f"[{n}] [{s['title']}]({s['url']}) - {s['org']}" for n, s in enumerate(result["sources"], start=1))
        if result["suggestions"]:
            text += "\n\n**These topics may help. Tap one:**"
        st.session_state.suggestions = result["suggestions"]
        st.session_state.chat += [("user", question), ("assistant", text)]
        st.rerun()
