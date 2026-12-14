import re, html, sys
from pathlib import Path
src = Path(sys.argv[1]); out = Path(sys.argv[2]); lines = src.read_text(encoding="utf-8").splitlines()
def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(https?://[^\s<)]+)", r'<a href="\1" target="_blank" rel="noopener noreferrer">\1</a>', t)
    t = re.sub(r"reports/(paid|growth|content|pmm|research|analytics|seo|lifecycle)\.md", r'<a href="reports/\1.md" target="_blank">reports/\1.md</a>', t)
    return t
body = []; i = 0; imgs = []
def flush_imgs():
    global imgs
    if imgs:
        body.append('<div class="figs">' + "".join(f'<figure><a href="{s}" target="_blank"><img src="{s}" alt="{html.escape(c)}" loading="lazy"></a><figcaption>{html.escape(c)}</figcaption></figure>' for c, s in imgs) + "</div>")
        imgs = []
while i < len(lines):
    l = lines[i]
    m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", l.strip())
    if m: imgs.append((m.group(1), m.group(2))); i += 1; continue
    if not l.strip(): i += 1; continue
    flush_imgs()
    if l.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
        hdr, rest = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
        body.append("<div class='tw'><table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in hdr) + "</tr>" + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rest) + "</table></div>")
        continue
    if re.match(r"^(\s*)(- |\d+\. )", l):
        tag = "ol" if re.match(r"^\d+\. ", l) else "ul"; items = []
        while i < len(lines) and re.match(r"^(\s*)(- |\d+\. )", lines[i]):
            s = lines[i]
            if s.startswith("   ") or s.startswith("  -"):
                items[-1] += "<ul><li>" + inline(re.sub(r"^\s*(- |\d+\. )", "", s)) + "</li></ul>"
            else:
                items.append(inline(re.sub(r"^(- |\d+\. )", "", s)))
            i += 1
        body.append(f"<{tag}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{tag}>"); continue
    h = re.match(r"^(#{1,4}) (.*)$", l)
    if h: body.append(f"<h{len(h.group(1))}>{inline(h.group(2))}</h{len(h.group(1))}>")
    else: body.append(f"<p>{inline(l)}</p>")
    i += 1
flush_imgs()
css = """
body{margin:0;background:#F4F4F1;color:#1D2321;font-family:-apple-system,"Segoe UI",Roboto,Arial,sans-serif;font-size:15.5px;line-height:1.6}
.wrap{max-width:920px;margin:0 auto;padding:28px 22px 80px;background:#fff;min-height:100vh}
.top{display:flex;gap:10px;align-items:center;font-size:13px;color:#5E6763;margin-bottom:6px}
.top a{color:#1F5F3F;font-weight:600;text-decoration:none}
.badge{background:#FDECEA;color:#B42318;border-radius:999px;padding:2px 10px;font-weight:600;font-size:12px}
h1{font-size:27px;line-height:1.25;margin:6px 0 4px}
h2{font-size:20px;margin:34px 0 10px;padding-top:14px;border-top:1px solid #E3E4DF}
h3{font-size:16.5px;margin:22px 0 6px;color:#1F5F3F}
p{margin:0 0 12px} li{margin:0 0 6px} ol,ul{padding-left:22px;margin:0 0 14px}
code{background:#F1F1EE;padding:1px 5px;border-radius:4px;font-size:13px}
.tw{overflow-x:auto;margin:6px 0 16px}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{border:1px solid #E3E4DF;padding:7px 9px;text-align:left;vertical-align:top}
th{background:#F6F6F3}
.figs{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:8px 0 18px}
figure{margin:0;border:1px solid #E3E4DF;border-radius:12px;overflow:hidden;background:#FAFAF8}
figure img{width:100%;max-height:520px;object-fit:contain;display:block;background:#F0F0EC}
figcaption{padding:8px 10px;font-size:12.5px;color:#5E6763}
a{color:#1F5F3F}
"""
doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)}</title><style>{css}</style></head>
<body><div class="wrap"><div class="top"><a href="index.html">← War room</a></div>
{chr(10).join(body)}
</div></body></html>"""
out.write_text(doc, encoding="utf-8"); print("ok", out, len(doc))
