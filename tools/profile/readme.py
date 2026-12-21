"""Build provider-specific README and offline HTML proof from the same links."""
from pathlib import Path
from html import escape
from urllib.parse import urlencode
from render import ROOT, PRIMARY, SOCIAL, PROJECTS, stack_description

LINKS = {x[0]:(x[1],x[2]) for x in (*PRIMARY,*SOCIAL)}
LINKS.update({p[0]:(f"{p[1]}. {' '.join(p[3])}",p[4]) for p in PROJECTS})
ALTS = {"header":"Stalin Kay. I build apps for iPhone, iPad, Mac, and Android.",
        "links":"Links", "projects":"Projects", "stack":stack_description(), "footer":""}
ROWS = (("header",), ("links",), tuple(p[0] for p in PRIMARY), tuple(p[0] for p in SOCIAL), ("projects",),
        tuple(p[0] for p in PROJECTS[:2]), tuple(p[0] for p in PROJECTS[2:]), ("stack",), ("footer",))
CREDIT = "https://github.com/georgekobaidze/georgekobaidze"

def block(row, site):
    out = []
    for k in row:
        desc, url = LINKS[k] if k in LINKS else (ALTS[k], None)
        img = f'<img src="./assets/{k}.svg" width="{100//len(row)}%" align="top" alt="{escape(desc,quote=True)}">'
        if url and (".stalinkay.com/" in url):
            url += "?" + urlencode({"utm_source":site, "utm_medium":"referral", "utm_campaign":"developer_profiles", "utm_content":k})
        out.append(f'<a href="{escape(url,quote=True)}">{img}</a>' if url else img)
    return "".join(out)

def main():
    for site in ("github","gitlab"):
        rows = [block(r,site) for r in ROWS]
        ed = ROOT/"edition"/site
        ed.mkdir(parents=True,exist_ok=True)
        (ed/"README.md").write_text('<p align="center">\n'+'\n'.join(rows)+'\n</p>\n\n'
            f'Profile design adapted from [Giorgi Kobaidze]({CREDIT}). [MIT license](LICENSE).\n', encoding="utf-8")
    proof = "".join("<div class=\"row\">"+block(r,"github")+"</div>\n" for r in ROWS)
    (ROOT/"preview.html").write_text('''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Stalin Kay | Profile preview</title><style>
body{background:#08080b;color:#c5c5ca;margin:0;font:16px system-ui}
main{max-width:880px;margin:0 auto}.row{display:flex;align-items:stretch}
.row>a{display:block;flex:1}.row>a img,.row>img{display:block;width:100%;height:auto}
p{text-align:center}.credit{color:#ffcd00}
</style><main>'''+proof+f'<p>Adapted from <a class="credit" href="{CREDIT}">Giorgi Kobaidze’s MIT-licensed profile</a>.</p></main></html>', encoding="utf-8")

if __name__ == "__main__":
    main()
