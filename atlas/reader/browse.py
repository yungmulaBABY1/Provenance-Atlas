"""Relative links and a local filter over the same verified pages."""
from .render import HERE, REVISION, detail, esc, p


def browse(items):
    rows = []
    for slug, title, subtitle, ev in items:
        rows.append(
            f'<section><a href="{esc(slug)}/index.html"><h2>{esc(title)}</h2></a>'
            + p(subtitle) + p(f"{len(ev.rows)} records · {len(ev.files)} receipts", "mono")
            + detail("Receipt SHA-256", ev.files) + "</section>"
        )
    css = (HERE / "style.css").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Browse · Research Atlas</title>
<style>{css}
main,nav{{max-width:870px}}section a{{padding:0}}section h2{{margin:0}}
</style>
</head>
<body>
<header><nav><b>Provenance <em>Atlas</em></b>Offline reader</nav></header>
<main>
<div class="kicker">Research Atlas / Read only</div>
<h1>Browse investigations</h1>
<p>Open a paper or question. Counts describe records on file, not strength of evidence.</p>
<div class="filter" hidden><input type="search" aria-label="Filter investigations" placeholder="Filter by title, ID or DOI"><output></output></div>
{''.join(rows)}
<footer>Receipt source commit <code>{REVISION}</code></footer>
</main>
<script>
const search = document.querySelector('input');
const pages = Array.from(document.querySelectorAll('section'));
function filter() {{
  const value = search.value.trim().toLowerCase();
  pages.forEach(el => el.hidden = ![el.querySelector('a'), el.querySelector('p')].some(row => row.textContent.toLowerCase().includes(value)) &&
    !el.querySelector('a').getAttribute('href').includes(value));
  document.querySelector('output').textContent = pages.filter(el => !el.hidden).length + ' / ' + pages.length;
}}
search.addEventListener('input', filter);
document.querySelector('.filter').hidden = false;
filter();
</script>
</body>
</html>
""".encode()
