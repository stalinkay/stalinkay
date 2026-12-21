"""Build provider-specific README and offline HTML proof from the same links."""
from pathlib import Path
from html import escape
from urllib.parse import urlencode
from render import ROOT, PRIMARY, SOCIAL, PROJECTS, stack_description

LINKS = {x[0]:(x[1],x[2]) for x in (*PRIMARY,*SOCIAL)}
LINKS.update({p[0]:(f"{p[1]}. {' '.join(p[3])}",p[4]) for p in PROJECTS})
ALTS = {"header":"Stalin Kay. Software Engineer, Marketer, and Music Producer. I build apps for iPhone, iPad, Mac, and Android.",
        "links":"Links", "projects":"Projects", "stack":stack_description(), "footer":""}
CREDIT = "https://github.com/georgekobaidze/georgekobaidze"

def rows_for(site):
    if site == "gitlab":
        return (("header",),("links",),tuple(p[0] for p in PRIMARY),
                tuple(p[0] for p in SOCIAL[:2]),tuple(p[0] for p in SOCIAL[2:]),("stack",),("projects",),
                *((p[0],) for p in PROJECTS),("footer",))
    return (("header",),("links",),tuple(p[0] for p in PRIMARY),tuple(p[0] for p in SOCIAL),("projects",),
            tuple(p[0] for p in PROJECTS[:2]),tuple(p[0] for p in PROJECTS[2:]),("stack",),("footer",))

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
    import argparse
    p = argparse.ArgumentParser()
    marker = ROOT/"tools"/"profile"/"edition.txt"
    p.add_argument("--edition",choices=("github","gitlab"),default=marker.read_text().strip() if marker.exists() else "github")
    p.add_argument("--out",type=Path,default=ROOT/"README.md")
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    rows=[block(r,args.edition) for r in rows_for(args.edition)]
    args.out.write_text('<p align="center">\n'+'\n'.join(rows)+'\n</p>\n\n'
        f'Profile design adapted from [Giorgi Kobaidze]({CREDIT}). [MIT license](LICENSE).\n',encoding="utf-8")

if __name__=="__main__":
    main()
