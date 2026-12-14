"""Lions vs Vikings (Sun Dec 20 2026, 8:20PM) highlight for LOCKEROOM, Me & You and M!X sites.

The section removes itself at 2026-12-21T05:00:00Z (start of Mon Dec 21,
Detroit time). Usage: python3 build.py OUTDIR  -> OUTDIR/<venue>.html snippets.
Each snippet expects the flyer at IMG (path on that venue's own site).
"""
import sys, os, html

UNTIL = "2026-12-21T05:00:00Z"
FONT = '<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;600&display=swap" rel="stylesheet">'
CSS = """<style>
#wh-lv20{--n:#04121f;--c:#0a2236;--l:#1d4468;--b:#0076b6;--s:#b0b7bc;--o:#f2f6f9;--a:#a9bccb;
 all:initial;display:block;box-sizing:border-box;background:radial-gradient(ellipse at 50% 0%,rgba(0,118,182,.55),transparent 65%),var(--n);
 color:var(--o);font-family:Inter,system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.5;padding:40px 16px 44px;text-align:center;border-top:3px solid var(--b);border-bottom:3px solid var(--b)}
#wh-lv20 *{box-sizing:border-box;margin:0;padding:0}
#wh-lv20 .w{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:28px;max-width:980px;margin:0 auto}
#wh-lv20 .f{flex:0 0 260px;display:block;border-radius:14px;overflow:hidden;box-shadow:0 12px 32px rgba(0,0,0,.5);border:1px solid var(--l)}
#wh-lv20 .f img{display:block;width:260px;height:462px;object-fit:cover}
#wh-lv20 .t{flex:1 1 320px;max-width:560px;text-align:left}
#wh-lv20 .k{font-family:"Bebas Neue",Impact,"Arial Narrow",sans-serif;color:var(--s);letter-spacing:3px;font-size:20px}
#wh-lv20 h2{font-family:"Bebas Neue",Impact,"Arial Narrow",sans-serif !important;font-weight:400 !important;color:var(--o);font-size:clamp(40px,6.5vw,64px) !important;line-height:.95 !important;margin:6px 0 10px;letter-spacing:1px !important;text-transform:none}
#wh-lv20 h2 span{color:#4fb3ec}
#wh-lv20 .s{color:var(--a);font-size:17px;margin-bottom:14px}
#wh-lv20 ul{list-style:none;font-size:16px;margin-bottom:14px}
#wh-lv20 li{padding-left:20px;position:relative;margin-bottom:4px}
#wh-lv20 li:before{content:"\\2605";position:absolute;left:0;color:#4fb3ec;font-size:13px;top:2px}
#wh-lv20 .a{font-size:14px;color:var(--a);margin-bottom:16px}
#wh-lv20 .a strong{color:var(--o)}
#wh-lv20 .bt{display:flex;flex-wrap:wrap;gap:8px}
#wh-lv20 a.x{display:inline-block;font-family:"Bebas Neue",Impact,sans-serif;font-size:19px;letter-spacing:1px;text-decoration:none;padding:8px 16px 6px;border-radius:4px;background:var(--b);color:#fff;border:1px solid var(--b)}
#wh-lv20 a.x.o{background:transparent;color:var(--o);border-color:var(--s)}
#wh-lv20 a.x:hover{filter:brightness(1.15)}
#wh-lv20 a:focus-visible{outline:2px solid #4fb3ec;outline-offset:3px}
@media(max-width:640px){#wh-lv20 .t{text-align:center}#wh-lv20 .bt{justify-content:center}#wh-lv20 ul{display:inline-block;text-align:left}}
</style>"""
SCRIPT = ('<script>(function(){var s=document.getElementById("wh-lv20");if(s&&Date.now()>=Date.parse(s.getAttribute("data-until")))'
          's.parentNode.removeChild(s);})();</script>')

VENUES = {
    "lockeroom": dict(
        name="LOCKEROOM", img="/images/events/lions-vikings-dec20.jpg",
        alt="LOCKEROOM Gameday flyer: Lions vs Vikings, Sunday December 20, 8:20PM. Hosted by Lady J, happy hour until 7PM, $1 wings until halftime.",
        title='Lions vs Vikings <span>Gameday</span> at the LOCKEROOM',
        sub="Sunday Night Football on Livernois, hosted by Lady J.",
        items=["Kickoff 8:20PM", "Happy hour until 7PM", "$1 wings until halftime"],
        addr="18290 Livernois Ave, Detroit", maps="18290+Livernois+Ave+Detroit+MI+48221",
        extra=('<a class="x" href="https://www.tablelist.com/venues/the-lockeroom" target="_blank" rel="noopener">Reserve on Tablelist</a><a class="x o" href="sms:+13134520816">Text to Reserve</a>', "Reservations: text 313.452.0816")),
    "me-and-you": dict(
        name="Me &amp; You", img="/lions-vikings-dec20.jpg",
        alt="Me & You Kitchen + Cocktails Lions Gameday flyer: Lions vs Vikings, Sunday December 20, 8:20PM. Happy hour until 7PM, $1 wings until halftime.",
        title='Lions vs Vikings <span>Gameday</span> at Me &amp; You',
        sub="Catch the game with great food and cocktails on Harper.",
        items=["Kickoff 8:20PM", "Happy hour until 7PM", "$1 wings until halftime"],
        addr="16801 Harper Ave, Detroit", maps="16801+Harper+Ave+Detroit+MI+48224",
        extra=('<a class="x" href="https://resy.com/cities/detroit-mi/venues/me-and-you" target="_blank" rel="noopener">Reserve on Resy</a><a class="x o" href="sms:+13134520816">Text to Reserve</a>', "Reservations: text 313.452.0816")),
    "mix-bricktown": dict(
        name="M!X Bricktown &amp; SANDBOX", img="/lions-vikings-dec20.jpg",
        alt="M!X Bricktown and Sandbox Outdoor Bar & Lounge Lions Football flyer: Lions vs Vikings, Sunday December 20, 8:20PM. $1 wings until halftime.",
        title='Lions vs Vikings at <span>M!X Bricktown</span> &amp; SANDBOX',
        sub="Watch the game downtown in Bricktown, inside at M!X or out at Sandbox Outdoor Bar &amp; Lounge.",
        items=["Kickoff 8:20PM", "$1 wings until halftime"],
        addr="641 Beaubien St, Detroit", maps="641+Beaubien+St+Detroit+MI+48226", extra=None),
}


def build(key):
    v = VENUES[key]
    lis = "".join(f"<li>{i}</li>" for i in v["items"])
    btn_extra = v["extra"][0] if v["extra"] else ""
    addr_extra = f' · {v["extra"][1]}' if v["extra"] and v["extra"][1] else ""
    sec = (f'<section id="wh-lv20" data-until="{UNTIL}" aria-label="Lions vs Vikings watch party, Sunday December 20">'
           f'<div class="w"><a class="f" href="{v["img"]}" target="_blank" rel="noopener">'
           f'<img src="{v["img"]}" width="260" height="462" alt="{html.escape(v["alt"])}"></a>'
           f'<div class="t"><p class="k">Sunday, December 20 · 8:20PM</p><h2>{v["title"]}</h2><p class="s">{v["sub"]}</p>'
           f'<ul>{lis}</ul><p class="a"><strong>{v["name"]}</strong> · {v["addr"]}{addr_extra}</p>'
           f'<div class="bt">{btn_extra}<a class="x{" o" if btn_extra else ""}" href="https://www.google.com/maps/search/?api=1&amp;query={v["maps"]}" target="_blank" rel="noopener">Directions</a>'
           f'<a class="x o" href="https://lionswatchparty.com">All Lions Watch Parties</a></div></div></div></section>')
    return ("<!-- LIONS-VIKINGS-2026-12-20 START: hides itself Mon Dec 21 2026 (midnight Detroit); delete this block after -->\n"
            + FONT + "\n" + CSS + "\n" + sec + "\n" + SCRIPT + "\n<!-- LIONS-VIKINGS-2026-12-20 END -->\n")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    for k in VENUES:
        with open(os.path.join(out, f"{k}-lions.html"), "w") as fh:
            fh.write(build(k))
        print("wrote", k)
