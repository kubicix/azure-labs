"""Lab 01 diagrams: the overview (one app, three ways) and one stack, light and dark, in the diagram-design default skin.

Writes docs/diagrams/lab01-overview(-dark).html and lab01-stack(-dark).html; export the SVGs to docs/images with the
diagram-design skill's scripts/export_svg.py.

    python docs/diagrams/lab01_diagrams.py <path to Azure_Public_Service_Icons/Icons>

The Azure icons come from Microsoft's Azure architecture icons (V25), embedded unmodified except for placement and
per-file id suffixes. The az CLI (Azure) and Bicep marks come from docs/diagrams/icons/.
"""
import base64
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AZ = Path(sys.argv[1])

TABLER_TERRAFORM = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
                    'stroke-linejoin="round"><path d="M15 15.5l-11.476 -6.216a1 1 0 0 1 -.524 -.88v-4.054a1.35 1.35 0 0 1 2.03 '
                    '-1.166l9.97 5.816v10.65a1.35 1.35 0 0 1 -2.03 1.166l-3.474 -2.027a1 1 0 0 1 -.496 -.863v-11.926" /> '
                    '<path d="M15 15.5l5.504 -3.21a1 1 0 0 0 .496 -.864v-3.576a1.35 1.35 0 0 0 -2.03 -1.166l-3.97 2.316" /></svg>')

AZURE = {
    'env': 'other/02989-icon-service-Container-Apps-Environments.svg',
    'worker': 'other/02884-icon-service-Worker-Container-App.svg',
    'pg': 'databases/10131-icon-service-Azure-Database-PostgreSQL-Server.svg',
    'files': 'storage/10400-icon-service-Azure-Fileshares.svg',
    'kv': 'security/10245-icon-service-Key-Vaults.svg',
    'mi': 'identity/10227-icon-service-Managed-Identities.svg',
    'acr': 'containers/10105-icon-service-Container-Registries.svg',
    'rg': 'general/10007-icon-service-Resource-Groups.svg',
}

LIGHT = dict(name='light', paper='#f5f5f5', ink='#2d3142', muted='#4f5d75', soft='#5a6580', accent='#bf4520', link='#2e5aa8',
             white='#ffffff', ink_rgb='45,49,66', acc_rgb='191,69,32', muted_rgb='79,93,117', terraform='#844FBA')
DARK = dict(name='dark', paper='#2d3142', ink='#f5f5f5', muted='#bfc0c0', soft='#949eb2', accent='#f08a59', link='#739fdf',
            white='#393e53', ink_rgb='245,245,245', acc_rgb='240,138,89', muted_rgb='191,192,192', terraform='#a98be0')

SANS = "'Geist', sans-serif"
MONO = "'Geist Mono', monospace"
SERIF = "'Instrument Serif', serif"


def suffix_ids(svg, suffix):
    for i in re.findall(r'id="([^"]+)"', svg):
        svg = svg.replace(f'id="{i}"', f'id="{i}-{suffix}"').replace(f'url(#{i})', f'url(#{i}-{suffix})')
    return svg


def azure_icon(key, x, y, size, suffix):
    """The official icon, unmodified except for placement; ids get a per-file suffix so icons never clash."""
    svg = (AZ / AZURE[key]).read_text(encoding='utf-8')
    svg = re.sub(r'<\?xml[^>]*>', '', svg).strip()
    svg = re.sub(r'<title>.*?</title>', '', svg)
    svg = suffix_ids(svg, suffix)
    svg = re.sub(r'<svg ', f'<svg x="{x}" y="{y}" ', svg, count=1)
    svg = re.sub(r'width="18" height="18"', f'width="{size}" height="{size}"', svg, count=1)
    return svg.replace('<svg ', '<svg aria-hidden="true" ', 1)


def azure_logo(x, y, size, suffix):
    """The Azure logo (devicon, MIT) as the mark for the az CLI."""
    svg = (HERE / 'icons' / 'azure-devicon.svg').read_text(encoding='utf-8').strip()
    svg = suffix_ids(svg, suffix)
    return svg.replace('<svg ', f'<svg aria-hidden="true" x="{x}" y="{y}" width="{size}" height="{size}" ', 1)


def bicep_logo(x, y, size):
    """The Bicep logo (Azure/bicep, MIT), embedded as a data URL."""
    data = base64.b64encode((HERE / 'icons' / 'bicep.png').read_bytes()).decode()
    return f'<image aria-hidden="true" x="{x}" y="{y}" width="{size}" height="{size}" href="data:image/png;base64,{data}"/>'


def terraform_logo(x, y, size, color):
    svg = TABLER_TERRAFORM.replace('currentColor', color)
    return svg.replace('<svg ', f'<svg aria-hidden="true" x="{x}" y="{y}" width="{size}" height="{size}" ', 1)


class Canvas:
    def __init__(self, c, slug):
        self.c, self.slug, self.o = c, slug, []
        self.a(f'<rect width="100%" height="100%" fill="{c["paper"]}"/>')
        self.a(f'<rect width="100%" height="100%" fill="url(#{slug}-dots)" opacity="0.55"/>')

    def a(self, s):
        self.o.append(s)

    def zone(self, x, y, w, h, text, label_w, icon=None, dashed=False):
        c = self.c
        dash = ' stroke-dasharray="6,4"' if dashed else ''
        stroke = f'rgba({c["ink_rgb"]},0.18)' if dashed else f'rgba({c["ink_rgb"]},0.14)'
        self.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="rgba({c["ink_rgb"]},0.02)" stroke="{stroke}" stroke-width="0.8"{dash}/>')
        self.a(f'<rect x="{x + 12}" y="{y - 7}" width="{label_w}" height="16" rx="2" fill="{c["paper"]}"/>')
        tx = x + 16
        if icon:
            self.a(azure_icon(icon, x + 16, y - 7, 14, f'{c["name"]}-{x}-{y}'))
            tx = x + 36
        self.a(f'<text x="{tx}" y="{y + 4}" fill="{c["soft"]}" font-size="7" font-family="{MONO}" letter-spacing="0.14em">{text}</text>')

    def node(self, x, y, w, h, kind, tag, name, sub, name_y=None):
        c = self.c
        fill, stroke, tagstroke, tagtext = {
            'focal': (f'rgba({c["acc_rgb"]},0.08)', c['accent'], f'rgba({c["acc_rgb"]},0.50)', c['accent']),
            'svc': (c['white'], c['ink'], f'rgba({c["ink_rgb"]},0.40)', c['ink']),
            'ext': (f'rgba({c["ink_rgb"]},0.03)', f'rgba({c["ink_rgb"]},0.30)', f'rgba({c["ink_rgb"]},0.22)', c['soft']),
            'store': (f'rgba({c["ink_rgb"]},0.05)', c['muted'], f'rgba({c["muted_rgb"]},0.50)', c['muted']),
            'client': (f'rgba({c["muted_rgb"]},0.10)', c['soft'], f'rgba({c["muted_rgb"]},0.40)', c['soft']),
        }[kind]
        self.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{c["paper"]}"/>')
        self.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
        tw = max(24, len(tag) * 6 + 8)
        self.a(f'<rect x="{x + 8}" y="{y + 8}" width="{tw}" height="12" rx="2" fill="transparent" stroke="{tagstroke}" stroke-width="0.8"/>')
        self.a(f'<text x="{x + 8 + tw / 2:g}" y="{y + 17}" fill="{tagtext}" font-size="7" font-family="{MONO}" text-anchor="middle" letter-spacing="0.08em">{tag}</text>')
        cx = x + w / 2
        ny = name_y if name_y is not None else y + h / 2 + 10
        self.a(f'<text x="{cx:g}" y="{ny:g}" fill="{c["ink"]}" font-size="12" font-weight="600" font-family="{SANS}" text-anchor="middle">{name}</text>')
        self.a(f'<text x="{cx:g}" y="{ny + 16:g}" fill="{c["muted"]}" font-size="9" font-family="{MONO}" text-anchor="middle">{sub}</text>')

    def icon(self, key, x, y, size=20):
        self.a(azure_icon(key, x, y, size, f'{self.c["name"]}-{key}-{x}-{y}'))

    def label(self, x, y, w, text, kind='muted'):
        c = self.c
        col = c['link'] if kind == 'link' else c['muted']
        lines = text if isinstance(text, list) else [text]
        h = 12 * len(lines)
        self.a(f'<rect x="{x - w / 2:g}" y="{y - 9}" width="{w}" height="{h}" rx="2" fill="{c["paper"]}"/>')
        for i, t in enumerate(lines):
            self.a(f'<text x="{x:g}" y="{y + 12 * i}" fill="{col}" font-size="8" font-family="{MONO}" text-anchor="middle" letter-spacing="0.08em">{t}</text>')

    def path(self, d, kind='muted', dashed=False, arrow=True):
        c = self.c
        col = {'link': c['link'], 'muted': c['muted'], 'accent': c['accent']}[kind]
        mk = {'link': 'arrow-link', 'muted': 'arrow', 'accent': 'arrow-accent'}[kind]
        extra = ' stroke-dasharray="4,3"' if dashed else ''
        sw = '1' if dashed else '1.2'
        end = f' marker-end="url(#{self.slug}-{mk})"' if arrow else ''
        self.a(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"{extra}{end}/>')

    def legend(self, y, items, lines):
        c = self.c
        self.a(f'<line x1="20" y1="{y}" x2="940" y2="{y}" stroke="rgba({c["ink_rgb"]},0.10)" stroke-width="0.8"/>')
        self.a(f'<text x="20" y="{y + 16}" fill="{c["muted"]}" font-size="8" font-family="{MONO}" letter-spacing="0.18em">LEGEND</text>')
        sw = {
            'focal': (f'rgba({c["acc_rgb"]},0.08)', c['accent'], ''), 'svc': (c['white'], c['ink'], ''),
            'store': (f'rgba({c["ink_rgb"]},0.05)', c['muted'], ''),
            'ext': (f'rgba({c["ink_rgb"]},0.03)', f'rgba({c["ink_rgb"]},0.30)', ''),
            'client': (f'rgba({c["muted_rgb"]},0.10)', c['soft'], ''),
            'rg': ('none', f'rgba({c["ink_rgb"]},0.30)', ' stroke-dasharray="3,2"'),
        }
        x, ty = 20, y + 36
        for k, t in items:
            f, s, d = sw[k]
            self.a(f'<rect x="{x}" y="{ty - 8}" width="14" height="10" rx="2" fill="{f}" stroke="{s}" stroke-width="1"{d}/>')
            self.a(f'<text x="{x + 20}" y="{ty}" fill="{c["muted"]}" font-size="8.5" font-family="{SANS}">{t}</text>')
            x += 20 + len(t) * 5 + 28
        for kind, dashed, arrow, t in lines:
            col = c['link'] if kind == 'link' else c['muted']
            mk = 'arrow-link' if kind == 'link' else 'arrow'
            dash = ' stroke-dasharray="4,3"' if dashed else ''
            end = f' marker-end="url(#{self.slug}-{mk})"' if arrow else ''
            self.a(f'<line x1="{x}" y1="{ty - 3}" x2="{x + 28}" y2="{ty - 3}" stroke="{col}" stroke-width="1.2"{dash}{end}/>')
            self.a(f'<text x="{x + 36}" y="{ty}" fill="{c["muted"]}" font-size="8.5" font-family="{SANS}">{t}</text>')
            x += 36 + len(t) * 5 + 28

    def body(self):
        return '\n    '.join(self.o)


def overview(c, slug):
    k = Canvas(c, slug)
    k.zone(280, 64, 592, 344, 'SHARED CONTAINER APPS ENVIRONMENT · NORTH EUROPE · FREE TRIAL ALLOWS ONE', 432, icon='env')
    rgs = [('rg-customerimport-demo', 88), ('rg-custimp-terraform', 192), ('rg-custimp-bicep', 296)]
    for name, y in rgs:
        k.zone(308, y, 248, 80, name.upper(), len(name) * 6 + 32, icon='rg', dashed=True)

    # arrows first: each tool deploys its own apps; every set of apps runs in the one environment
    for _, y in rgs:
        k.path(f'M 188,{y + 40} H 332')
    k.path('M 532,132 H 748 Q 756,132 756,140 V 200', dashed=True, arrow=False)
    k.path('M 532,232 H 668', dashed=True, arrow=False)
    k.path('M 532,336 H 748 Q 756,336 756,328 V 264', dashed=True, arrow=False)

    tools = [('CLI', 'az CLI', 'imperative script'), ('IAC', 'Terraform', 'azurerm + azapi'),
             ('IAC', 'Bicep', 'compiles to ARM JSON')]
    for (tag, name, sub), (_, y) in zip(tools, rgs):
        k.node(20, y + 8, 168, 64, 'svc', tag, name, sub)
        k.node(332, y + 12, 200, 56, 'svc', 'APPS', 'api / web / worker', '+ migrator job', name_y=y + 42)
    k.a(azure_logo(160, 104, 20, c['name']))
    k.a(terraform_logo(160, 208, 20, c['terraform']))
    k.a(bicep_logo(160, 312, 20))
    k.node(668, 200, 176, 64, 'focal', 'ENV', 'cae-custimp', 'Container Apps env')
    k.icon('env', 816, 206)

    k.legend(432, [('svc', 'Tool and apps'), ('focal', 'The one shared environment'), ('rg', 'Resource group')],
             [('muted', False, True, 'Deploys'), ('muted', True, False, 'Runs in')])
    return k.body(), 504


def stack(c, slug):
    k = Canvas(c, slug)
    k.zone(148, 80, 544, 384, 'CONTAINER APPS ENVIRONMENT', 196, icon='env')
    k.zone(716, 80, 196, 304, 'DATA', 64)
    k.zone(148, 504, 764, 96, 'IDENTITY AND SECRETS · NO PASSWORDS IN APP CONFIG', 300)

    # arrows first
    k.path('M 72,192 V 152 Q 72,144 80,144 H 172', 'link')                    # Browser -> Web
    k.path('M 124,224 H 356', 'link')                                            # Browser -> Api
    k.path('M 308,144 H 356', 'link')                                            # Web -> Api
    k.path('M 492,136 H 736')                                                    # Api -> Files
    k.path('M 492,328 H 736')                                                    # Api -> PostgreSQL
    k.path('M 776,176 V 216 Q 776,224 768,224 H 676')                            # Files -> Worker
    k.path('M 676,248 H 800 Q 808,248 808,256 V 288')                            # Worker -> PostgreSQL
    k.path('M 676,408 H 804 Q 812,408 812,400 V 352')                            # Migrator -> PostgreSQL
    k.path('M 492,556 H 380', dashed=True)                                       # identity -> Key Vault
    k.path('M 644,556 H 756', dashed=True)                                       # identity -> registry

    k.label(126, 134, 40, 'HTTPS', 'link')
    k.label(240, 214, 72, 'CSV UPLOAD', 'link')
    k.label(332, 134, 32, 'REST', 'link')
    k.label(614, 126, 68, 'STORE FILE')
    k.label(722, 214, 64, 'READ FILE')
    k.label(742, 266, 76, ['CLAIM JOB', 'SKIP LOCKED'])
    k.label(744, 398, 48, 'SCHEMA')
    k.label(436, 546, 80, 'SECRETS USER')
    k.label(700, 546, 52, 'ACRPULL')

    # nodes
    k.node(20, 192, 104, 64, 'client', 'USER', 'Browser', '', name_y=232)
    k.node(172, 112, 136, 64, 'svc', 'UI', 'Web', 'Blazor Server')
    k.node(356, 112, 136, 240, 'focal', 'API', 'Api', 'ASP.NET Core', name_y=236)
    k.node(540, 200, 136, 64, 'svc', 'WORKER', 'Worker', 'no ingress')
    k.icon('worker', 648, 206)
    k.node(540, 376, 136, 64, 'svc', 'JOB', 'Migrator', 'manual job')
    k.icon('worker', 648, 382)
    k.node(736, 112, 152, 64, 'store', 'FILES', 'Azure Files', 'uploads')
    k.icon('files', 860, 118)
    k.node(736, 288, 152, 64, 'store', 'DB', 'PostgreSQL 17', 'Flexible B1ms')
    k.icon('pg', 860, 294)
    k.node(228, 524, 152, 64, 'ext', 'VAULT', 'Key Vault', 'RBAC')
    k.icon('kv', 352, 530)
    k.node(492, 524, 152, 64, 'ext', 'MI', 'User-assigned', 'identity')
    k.icon('mi', 616, 530)
    k.node(756, 524, 136, 64, 'ext', 'ACR', 'Container Registry', 'admin user off')
    k.icon('acr', 864, 530)

    k.legend(624, [('focal', 'Hub service'), ('svc', 'Container app'), ('store', 'Data'), ('ext', 'Azure resource'),
                   ('client', 'Client')],
             [('link', False, True, 'HTTP(S)'), ('muted', False, True, 'Data access'), ('muted', True, True, 'Role assignment')])
    return k.body(), 680


PAGES = {
    'lab01-overview': (overview, 'Lab 01: one app, three ways to deploy it', 'Overview · Lab 01',
                       'One app, three ways to deploy it',
                       'The az CLI, Terraform and Bicep each deploy the api, web and worker apps and the migrator job into '
                       'their own resource group, and all three sets run in the one shared Container Apps environment '
                       'cae-custimp in North Europe, because a Free Trial allows only one.'),
    'lab01-stack': (stack, 'Lab 01: one stack', 'Architecture · Lab 01',
                    'One stack, the same shape for cli, terraform and bicep',
                    'A browser reaches the Blazor web app and the api over HTTPS; the api stores uploaded CSV files on Azure '
                    'Files and writes to PostgreSQL 17, the worker reads the files and claims jobs with SKIP LOCKED, the '
                    'migrator applies the schema, and one user-assigned identity holds Secrets User on Key Vault and '
                    'AcrPull on the registry.'),
}


def page(build, c, slug, title, eyebrow, h1, desc):
    body, height = build(c, slug)
    dot = f'rgba({c["ink_rgb"]},0.10)'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{
      --color-paper: {c["paper"]}; --color-ink: {c["ink"]}; --color-muted: {c["muted"]}; --color-accent: {c["accent"]};
      --font-sans: 'Geist', system-ui, sans-serif;
      --font-serif: 'Instrument Serif', serif;
      --font-mono: 'Geist Mono', ui-monospace, monospace;
    }}
    body {{ font-family: var(--font-sans); background: var(--color-paper); color: var(--color-ink);
      min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 3rem 2rem; }}
    .frame {{ max-width: 1200px; width: 100%; min-width: 0; }}
    .eyebrow {{ font-family: var(--font-mono); font-size: 0.66rem; font-weight: 500; letter-spacing: 0.18em;
      text-transform: uppercase; color: var(--color-muted); margin-bottom: 0.5rem; }}
    h1 {{ font-family: var(--font-serif); font-size: clamp(1.5rem, 2.4vw + 0.75rem, 2rem); font-weight: 400;
      letter-spacing: -0.02em; line-height: 1.15; color: var(--color-ink); margin-bottom: 1.5rem; }}
    .diagram-container {{ width: 100%; overflow-x: auto; }}
    svg.diagram {{ width: 100%; min-width: 960px; display: block; }}
    @media print {{ .diagram-container {{ overflow-x: visible; }} svg.diagram {{ min-width: 0; }} }}
  </style>
</head>
<body>
  <div class="frame">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{h1}</h1>
    <div class="diagram-container">
    <svg class="diagram" viewBox="0 0 960 {height}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{slug}-title {slug}-desc">
    <title id="{slug}-title">{title}</title>
    <desc id="{slug}-desc">{desc}</desc>
    <defs>
      <pattern id="{slug}-dots" width="22" height="22" patternUnits="userSpaceOnUse">
        <circle cx="1" cy="1" r="0.9" fill="{dot}"/>
      </pattern>
      <marker id="{slug}-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{c["muted"]}"/></marker>
      <marker id="{slug}-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{c["accent"]}"/></marker>
      <marker id="{slug}-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{c["link"]}"/></marker>
    </defs>
    {body}
    </svg>
    </div>
  </div>
</body>
</html>
'''


for base, (build, title, eyebrow, h1, desc) in PAGES.items():
    for c, suffix in ((LIGHT, ''), (DARK, '-dark')):
        slug = base + suffix
        (HERE / f'{slug}.html').write_text(page(build, c, slug, title, eyebrow, h1, desc), encoding='utf-8', newline='\n')
print('written')
