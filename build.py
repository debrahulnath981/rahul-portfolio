"""Build the portfolio's static pages and discovery metadata."""
import json
import os
import re
from datetime import date
from hashlib import sha256
from html import escape
from pathlib import Path
from shutil import copytree
from urllib.parse import urlsplit
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist' / 'client'
ASSETS = ROOT / 'assets'
ASSET_VERSION = sha256((ASSETS / 'site.css').read_bytes() + (ASSETS / 'site.js').read_bytes()).hexdigest()[:12]
CONTENT = json.loads((ROOT / 'content' / 'portfolio.json').read_text(encoding='utf-8'))
PROJECTS = CONTENT['projects']
CONTACT = CONTENT['contact']
FORM_SETTINGS = json.loads((ROOT / 'content' / 'contact.json').read_text(encoding='utf-8'))
FORM_URL = FORM_SETTINGS.get('app_script_url', '').strip()
if FORM_URL and not re.fullmatch(r'https://script\.google\.com/macros/s/[A-Za-z0-9_-]+/exec', FORM_URL):
    raise SystemExit('Use the Google Apps Script Web app URL ending in /exec in content/contact.json.')
PROFILE = json.loads((ROOT / 'content' / 'profile.json').read_text(encoding='utf-8'))
UPDATES = sorted(
    json.loads((ROOT / 'content' / 'updates.json').read_text(encoding='utf-8')),
    key=lambda item: date.fromisoformat(item['date']),
    reverse=True,
)
CATEGORIES = {'geoai': 'Geospatial AI', 'environment': 'Environmental research', 'cartography': 'Digital cartography'}

NAME = 'Rahul Debnath'
DISCIPLINES = 'GIS · Remote sensing · Geospatial AI'
PROFILE_IMAGE = 'rahul-debnath.jpg'
RESUME_PDF = '/assets/documents/rahul-debnath-resume.pdf'
TOPICS = (
    ('opportunity', 'Employment and internships'),
    ('collaboration', 'GIS and mapping collaboration'),
    ('research', 'Research and academic projects'),
    ('other', 'Professional introductions'),
)
PERSON_DESCRIPTION = PROFILE['summary']
HOME_DESCRIPTION = PROFILE['search_description']
INDEXABLE = os.environ.get('SITE_INDEXABLE', '1') == '1'
ORIGIN = os.environ.get('SITE_ORIGIN', 'https://debrahulnath981.github.io/rahul-portfolio').rstrip('/')
parsed_origin = urlsplit(ORIGIN)
BASE_PATH = parsed_origin.path
if (
    parsed_origin.scheme != 'https'
    or not parsed_origin.hostname
    or parsed_origin.query
    or parsed_origin.fragment
    or parsed_origin.username
    or parsed_origin.password
    or not re.fullmatch(r'(?:/[A-Za-z0-9._-]+)*', BASE_PATH)
):
    raise SystemExit('SITE_ORIGIN must be the HTTPS website URL, optionally with the GitHub repository path.')

PERSON = {
    '@type': 'Person',
    'name': NAME,
    'description': PERSON_DESCRIPTION,
    'sameAs': [url for _, url in CONTACT['profiles']],
    'knowsAbout': ['Geographic information systems', 'Remote sensing', 'Geospatial artificial intelligence', 'Spatial statistics', 'Digital cartography'],
    'alumniOf': {'@type': 'CollegeOrUniversity', 'name': 'Sadhu Ramchand Murmu University of Jhargram'}
}
if INDEXABLE:
    PERSON.update({
        '@id': f'{ORIGIN}/#rahul-debnath',
        'url': f'{ORIGIN}/',
        'image': f'{ORIGIN}/assets/{PROFILE_IMAGE}',
    })

NAV = [
    ('About', '/#about'),
    ('Professional Practice', [
        ('Current work', '/#professional-work'),
        ('Expertise', '/#expertise'),
        ('Experience', '/#experience'),
    ]),
    ('Projects', [
        ('All projects', '/projects/#project-index'),
        *[(label, f'/projects/?category={key}#project-index') for key, label in CATEGORIES.items()],
        ('Graduate dissertation', '/projects/dulung-soil-erosion/'),
    ]),
    ('Research', [
        ('Published research', '/#research'),
        ('Conference presentations', '/#presentations'),
    ]),
    ('Credentials', '/credentials/'),
    ('Résumé', '/resume/'),
    ('Contact', '/#contact'),
]
PAGES = []


def nav(active):
    items = []
    for label, destination in NAV:
        current = ' aria-current="page"' if label == active else ''
        if isinstance(destination, str):
            items.append(f'<a href="{escape(destination)}"{current}>{label}</a>')
            continue
        links = ''.join(f'<a href="{escape(url)}">{escape(name)}</a>' for name, url in destination)
        current_class = ' is-current' if label == active else ''
        items.append(f'<details class="nav-group{current_class}"><summary>{label}</summary><div class="nav-panel">{links}</div></details>')
    return ''.join(items)


def page(path, title, description, active, body, schema=None, social_image='river-aerial.webp'):
    url = ORIGIN + path if INDEXABLE and path else ''
    robots = 'index, follow, max-image-preview:large' if url else 'noindex, nofollow'
    canonical = ''
    if url:
        canonical = f"""
  <link rel="canonical" href="{escape(url)}">
  <meta property="og:url" content="{escape(url)}">
  <meta property="og:image" content="{escape(f'{ORIGIN}/assets/{social_image}')}">
  <meta name="twitter:card" content="summary_large_image">"""
    structured_data = ''
    if schema:
        data = dict(schema)
        if url:
            data['url'] = url
        if url and path == '/':
            website = {'@type': 'WebSite', 'url': url, 'name': NAME}
            data = {'@graph': [website, data]}
        markup = json.dumps({'@context': 'https://schema.org', **data}, ensure_ascii=False).replace('<', '\\u003c')
        structured_data = f'<script type="application/ld+json">{markup}</script>'
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <meta name="robots" content="{robots}">
  <meta name="theme-color" content="#0c0c12">
  <meta property="og:site_name" content="Rahul Debnath">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:type" content="website">{canonical}
  <link rel="icon" href="/assets/site-favicon.png" type="image/png">
  <link rel="stylesheet" href="/assets/site.css?v={ASSET_VERSION}">
  <script src="/assets/site.js?v={ASSET_VERSION}" defer></script>
  {structured_data}
</head>
<body data-site-root="{BASE_PATH}/">
  <a class="skip" href="#main">Skip to content</a>
  <header class="masthead">
    <div class="shell header-inner">
      <a class="brand" href="/" aria-label="Rahul Debnath, home"><img class="mark" src="/assets/favicon.png" alt="" width="38" height="38"><span>Rahul Debnath</span></a>
      <div class="header-actions">
        <a class="header-message" href="/#contact" data-open-message aria-label="Message Rahul" aria-haspopup="dialog">
          <span class="message-icon" aria-hidden="true"></span>
        </a>
        <button class="menu-toggle" type="button" aria-controls="main-navigation" aria-expanded="false">Menu <span aria-hidden="true"></span></button>
      </div>
      <nav class="main-nav" id="main-navigation" aria-label="Main navigation">{nav(active)}</nav>
    </div>
  </header>
  <main id="main">
    {body}
  </main>
  <footer class="site-footer">
    <div class="shell footer-inner">
      <div><a class="footer-name" href="/">Rahul Debnath</a><p>{DISCIPLINES}</p></div>
      <nav aria-label="Footer navigation"><a href="/projects/">Projects</a><a href="/credentials/">Credentials</a><a href="/resume/">Résumé</a><a href="/#contact">Contact</a></nav>
    </div>
  </footer>
  <a class="message-trigger" href="/#contact" data-open-message aria-haspopup="dialog">
    <span class="message-icon" aria-hidden="true"></span>Message Rahul
  </a>
  <dialog class="message-drawer" id="message-drawer" aria-labelledby="drawer-title">
    <div class="drawer-header">
      <h2 id="drawer-title">Message Rahul</h2>
      <button type="button" class="drawer-close" aria-label="Close message panel" data-close-message>×</button>
    </div>
    <p class="contact-lede">Tell me what you’d like to work on. I’ll reply to the email you provide.</p>
    {message_form('drawer')}
  </dialog>
</body>
</html>
"""


def write(path, html):
    target = DIST / path.removeprefix('/')
    if path.endswith('/'):
        target /= 'index.html'
        PAGES.append(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if BASE_PATH:
        html = re.sub(r'\b(href|src)="/(?!/)', rf'\1="{BASE_PATH}/', html)
    target.write_text('\n'.join(line.rstrip() for line in html.splitlines()) + '\n', encoding='utf-8')


def project_path(project):
    return f'/projects/{project["slug"]}/'


def cards(heading='h3'):
    blocks = []
    for project in PROJECTS:
        title = escape(project['title'])
        image = project.get('image')
        preview = '<div class="card-image map-pattern" aria-hidden="true"></div>'
        if image:
            preview = f'<div class="card-image"><img src="/assets/{escape(image)}" alt="" width="960" height="540" loading="lazy" decoding="async"><span class="image-credit">Illustrative preview</span></div>'
        blocks.append(f"""
      <article class="project-card" data-category="{escape(project['category'])}">
        <a class="project-link" href="{project_path(project)}">
          {preview}
          <div class="card-body">
            <p class="eyebrow">{escape(project['discipline'])}</p>
            <{heading} class="card-title">{title}</{heading}>
            <p>{escape(project['description'])}</p>
            <span class="card-meta">{escape(project['place'])}</span>
          </div>
        </a>
      </article>""")
    return '<div class="project-grid">' + ''.join(blocks) + '</div>'


def profile_links():
    items = []
    for label, url in CONTACT['profiles']:
        items.append(f'<li><a href="{escape(url)}">{escape(label)}</a></li>')
    return '<ul class="profile-links" aria-label="Professional profiles">' + ''.join(items) + '</ul>'


def message_form(prefix):
    if not FORM_URL:
        email = escape(CONTACT['email'])
        return f'<p><a class="button button-mint" href="mailto:{email}">Email Rahul</a></p>'
    options = ''.join(f'<option value="{key}">{escape(label)}</option>' for key, label in TOPICS)
    return f"""
      <form class="message-form" action="{escape(FORM_URL)}" method="post" data-receipt="{prefix}-receipt">
        <div class="form-pair">
          <label for="{prefix}-name">Your name <span>*</span>
            <input id="{prefix}-name" name="name" autocomplete="name" maxlength="100" placeholder="Full name" required>
          </label>
          <label for="{prefix}-email">Email <span>*</span>
            <input id="{prefix}-email" name="email" type="email" autocomplete="email" maxlength="254" placeholder="you@example.com" required>
          </label>
        </div>
        <label for="{prefix}-organization">Organization <small>optional</small>
          <input id="{prefix}-organization" name="organization" autocomplete="organization" maxlength="140" placeholder="Company, university or team">
        </label>
        <label for="{prefix}-topic">What would you like to discuss? <span>*</span>
          <select id="{prefix}-topic" name="topic" required>
            <option value="">Choose a topic</option>{options}
          </select>
        </label>
        <label for="{prefix}-message">Your message <span>*</span>
          <textarea id="{prefix}-message" name="message" rows="4" maxlength="4000" placeholder="Tell me about the opportunity, project or question you have in mind." required></textarea>
        </label>
        <label for="{prefix}-link">Related link <small>optional</small>
          <input id="{prefix}-link" name="link" type="url" maxlength="500" placeholder="https://">
        </label>
        <label hidden>Leave blank <input name="website" autocomplete="off" tabindex="-1"></label>
        <p class="form-note">Required fields are marked *. Replies go to your email.</p>
        <button class="button button-mint form-submit" type="submit">Send message</button>
        <input type="hidden" name="request_id">
      </form>
      <p class="form-status" role="status" aria-atomic="true" hidden></p>
      <iframe id="{prefix}-receipt" name="{prefix}-receipt" class="message-receipt"
        src="about:blank" title="Message delivery status" hidden></iframe>"""


def file_links(documents):
    return '<ul class="document-links">' + ''.join(
        f'<li><a href="{escape(url)}">{escape(label)}</a></li>' for label, url in documents
    ) + '</ul>'


def supporting_documents(documents, empty='Supporting files will be added here.'):
    if not documents:
        return f'<p class="empty-state">{escape(empty)}</p>'
    return file_links(documents)


def expertise_cards():
    cards = []
    for title, intro, tools in PROFILE['expertise']:
        items = ''.join(f'<li>{escape(tool)}</li>' for tool in tools)
        cards.append(f'<article class="skill-card"><h3>{escape(title)}</h3><p>{escape(intro)}</p><ul class="skill-list">{items}</ul></article>')
    return '<div class="skill-grid">' + ''.join(cards) + '</div>'


def experience_list(entries):
    cards = []
    for date, title, organization, *description in entries:
        summary = f'<p>{escape(description[0])}</p>' if description else ''
        cards.append(f'<li><span class="entry-date">{escape(date)}</span><div><h3>{escape(title)}</h3><p class="entry-meta">{escape(organization)}</p>{summary}</div></li>')
    return '<ol class="timeline">' + ''.join(cards) + '</ol>'


def practice_cards():
    cards = []
    for item in PROFILE['practice']:
        details = ''
        if item.get('project'):
            details = f'<a class="text-link" href="{escape(item["project"])}">View case study</a>'
        cards.append(f"""
        <article class="practice-card" id="{escape(item['id'])}">
          <p class="eyebrow">{escape(item['label'])}</p>
          <h3>{escape(item['title'])}</h3>
          <p class="entry-meta">{escape(item['place'])}</p>
          <p>{escape(item['summary'])}</p>
          {details}
          <details class="evidence"><summary>Supporting documents</summary>{supporting_documents(item['documents'])}</details>
        </article>""")
    return '<div class="practice-grid">' + ''.join(cards) + '</div>'


def publication_cards():
    return '<div class="publication-grid">' + ''.join(f"""
        <article class="publication-card">
          <p class="eyebrow">{escape(topic)}</p>
          <h3><a href="{escape(url)}">{escape(title)}</a></h3>
          <p class="entry-meta">{escape(authors)}</p>
          <p>Geospatial and Earth System Science · Vol. 1, No. 2 · 2026</p>
        </article>""" for topic, title, authors, url in PROFILE['publications']) + '</div>'


def presentation_cards():
    cards = []
    for item in PROFILE['presentations']:
        summary = f'<p>{escape(item["summary"])}</p>' if item.get('summary') else ''
        cards.append(f"""
        <article class="record-card">
          <p class="eyebrow">{escape(item['type'])} · {escape(item['date'])}</p>
          <h3>{escape(item['title'])}</h3>
          <p class="entry-meta">{escape(item['event'])}</p>
          {summary}
          <details class="evidence"><summary>Supporting documents</summary>{supporting_documents(item['documents'])}</details>
        </article>""")
    return '<div class="record-list">' + ''.join(cards) + '</div>'


def credential_groups(heading='h2'):
    groups = {}
    for item in PROFILE['credentials']:
        groups.setdefault(item['category'], []).append(item)
    blocks = []
    for category, entries in groups.items():
        cards = []
        for item in entries:
            link = ''
            if item.get('file'):
                link = f'<a class="text-link" href="{escape(item["file"])}" aria-label="View certificate for {escape(item["title"])}">View certificate</a>'
            cards.append(f"""
          <li><div><p class="credential-name">{escape(item['title'])}</p><p class="entry-meta">{escape(item['issuer'])}</p></div>
            <div class="credential-date"><span>{escape(item['date'])}</span>{link}</div></li>""")
        blocks.append(f'<section class="credential-group"><{heading}>{escape(category)}</{heading}><ul class="credential-list">{"".join(cards)}</ul></section>')
    return ''.join(blocks)


def education_cards():
    return '<div class="education-grid">' + ''.join(f"""
      <article class="education-card">
        <p class="eyebrow">{escape(date)}</p>
        <h3>{escape(title)}</h3>
        <p class="entry-meta">{escape(organization)}</p>
      </article>""" for date, title, organization in PROFILE['education']) + '</div>'


def education_section():
    return f"""
    <section class="shell section" id="education" aria-labelledby="education-title">
      <div class="section-heading">
        <h2 id="education-title">Education &amp; <span class="gradient-text">credentials</span></h2>
        <a class="text-link" href="/credentials/">Explore certificates</a>
      </div>
      {education_cards()}
    </section>"""


def contact_area(heading='h2'):
    email = escape(CONTACT['email'])
    topics = ''.join(f'<li><a href="#contact-form" data-contact-topic="{key}">{escape(label)}</a></li>' for key, label in TOPICS)
    return f"""
    <section class="contact-section" id="contact" aria-labelledby="contact-title">
      <div class="shell section contact-layout">
        <div class="contact-copy">
          <{heading} id="contact-title">Let’s talk <span class="gradient-text">geospatial.</span></{heading}>
          <p class="contact-lede">I welcome conversations about GIS and remote sensing roles, environmental research and geospatial collaboration.</p>
          <ul class="contact-topics" aria-label="Message topics">{topics}</ul>
          <a class="contact-email" href="mailto:{email}">{email}</a>
          {profile_links()}
          <a class="button button-outline open-contact-panel" href="#contact-form" data-open-message aria-haspopup="dialog">Open message panel</a>
          <p class="contact-location">West Bengal, India</p>
        </div>
        <div class="contact-panel" id="contact-form">
          <h{'2' if heading == 'h1' else '3'}>Send a message</h{'2' if heading == 'h1' else '3'}>
          {message_form('contact')}
          <details class="delivery-info">
            <summary>How your message is delivered</summary>
            <p>Rahul can reply using the email address you provide.</p>
          </details>
        </div>
      </div>
    </section>"""


def latest_updates():
    if not UPDATES:
        return ''
    items = ''.join(f"""
          <li>
            <a href="{escape(item['url'])}">
              <span class="update-publisher">{escape(item['publisher'])}</span>
              <span>{escape(item['title'])}</span>
            </a>
          </li>""" for item in UPDATES)
    return f"""
    <section class="latest-updates" aria-label="Latest updates" data-update-ticker>
      <div class="updates-header">
        <h2>Latest updates</h2>
        <button class="updates-toggle" type="button" hidden>Pause updates</button>
      </div>
      <div class="updates-window">
        <div class="updates-track"><ul class="updates-list">{items}</ul></div>
      </div>
    </section>"""


def media_coverage(project):
    articles = [item for item in UPDATES if item.get('project') == project['slug']]
    if not articles:
        return ''
    items = ''.join(f"""
          <li>
            <article class="coverage-card">
              <p class="entry-meta">{escape(item['publisher'])} · <time datetime="{escape(item['date'])}">{date.fromisoformat(item['date']).strftime('%d %B %Y').lstrip('0')}</time></p>
              <h3><a class="text-link" href="{escape(item['url'])}">{escape(item['title'])}</a></h3>
              <p>{escape(item['summary'])}</p>
            </article>
          </li>""" for item in articles)
    return f"""
        <section class="project-block split-section" id="media-coverage">
          <h2>Media coverage</h2>
          <ul class="coverage-list">{items}</ul>
        </section>"""


def about_hero():
    return f"""
    <section class="hero" id="about" aria-labelledby="intro-title">
      <div class="shell hero-inner">
        <figure class="hero-photo">
          <img src="/assets/{PROFILE_IMAGE}" alt="Rahul Debnath outdoors wearing a field hat" width="284" height="284" fetchpriority="high">
        </figure>
        <div class="hero-copy">
          <h1 id="intro-title">Rahul <span class="gradient-text">Debnath</span></h1>
          <p class="hero-role">GIS · Remote sensing · Geospatial AI</p>
          <p class="hero-description">{escape(PROFILE['summary'])}</p>
          <div class="button-row">
            <a class="button button-mint" href="/#professional-work">Explore my work</a>
            <a class="button button-outline" href="/resume/">View résumé</a>
          </div>
          {latest_updates()}
          <p class="hero-bio">{escape(PROFILE['bio'])}</p>
          {profile_links()}
        </div>
        <a class="hero-study study-isoscape" href="/projects/india-isoscape/">
          <span class="study-art" aria-hidden="true"></span>
          <span class="study-label">Climate research</span>
          <strong>India Precipitation Isoscape</strong>
        </a>
        <a class="hero-study study-chennai" href="/projects/chennai-flood-risk/">
          <span class="study-art" aria-hidden="true"></span>
          <span class="study-label">Urban GIS</span>
          <strong>Urban Flood Risk in Chennai</strong>
        </a>
      </div>
    </section>"""


write('/', page('/', f'{NAME} | GIS & Geoinformatics Portfolio', HOME_DESCRIPTION, 'About', f"""
    {about_hero()}
    <section class="shell section" id="expertise">
      <div class="section-heading"><h2>Expertise</h2><a class="text-link" href="/about/">More about my background</a></div>
      {expertise_cards()}
    </section>
    <div class="band">
      <section class="shell section" id="professional-work">
        <div class="section-heading"><h2>Professional practice</h2><a class="text-link" href="#experience">View experience</a></div>
        {practice_cards()}
      </section>
    </div>
    <section class="shell section editorial-split" id="experience">
      <div><h2>Professional experience</h2><a class="text-link section-link" href="/resume/">Full résumé</a></div>
      {experience_list(PROFILE['experience'])}
    </section>
    <div class="band">
      <section class="shell section" id="work">
        <div class="section-heading"><h2>Selected work</h2><a class="text-link" href="/projects/#project-index">All projects</a></div>
        {cards()}
      </section>
    </div>
    <section class="shell section" id="research">
      <div class="section-heading"><h2>Published research</h2><a class="text-link" href="{escape(dict(CONTACT['profiles'])['Google Scholar'])}">Google Scholar</a></div>
      {publication_cards()}
    </section>
    <section class="shell section section-divider editorial-split" id="presentations">
      <div><h2>Conferences &amp; presentations</h2></div>
      {presentation_cards()}
    </section>
    <div class="band">{education_section()}</div>
    {contact_area()}""", {'@type': 'ProfilePage', 'name': f'{NAME}’s portfolio', 'mainEntity': PERSON}, PROFILE_IMAGE))


project_description = 'Selected projects by Rahul Debnath covering geospatial AI in Mumbai, agricultural drought in Jhargram, isotope mapping across India, soil erosion, and a Python cartography prototype.'
write('/projects/', page('/projects/', f'Projects | {NAME}', project_description, 'Projects', f"""
    <section class="shell section archive-section">
      <p class="eyebrow">Portfolio</p>
      <h1>Geospatial projects</h1>
      <p class="page-intro archive-intro">Case studies in satellite data analysis, geostatistics, geospatial AI and digital cartography.</p>
      <section id="project-index" aria-label="Project case studies">
        <div class="project-filters" hidden>
          <label for="project-category">Filter by topic</label>
          <select id="project-category">
            <option value="">All projects</option>
            {''.join(f'<option value="{key}">{escape(label)}</option>' for key, label in CATEGORIES.items())}
          </select>
          <p class="filter-count" aria-live="polite"></p>
        </div>
        {cards('h2')}
      </section>
    </section>""", {
        '@type': 'CollectionPage', 'name': 'Geospatial projects',
        'mainEntity': {'@type': 'ItemList', 'itemListElement': [
            {'@type': 'ListItem', 'position': number, 'name': project['title'], **({'url': ORIGIN + project_path(project)} if INDEXABLE else {})}
            for number, project in enumerate(PROJECTS, start=1)
        ]}
    }))

for project in PROJECTS:
    title = escape(project['title'])
    path = project_path(project)
    tool_tags = ''.join(f'<li>{escape(tool)}</li>' for tool in project['tools'])
    workflow = ''.join(
        f'<li><h3>{escape(step)}</h3><p>{escape(detail)}</p></li>'
        for step, detail in project['workflow']
    )
    related = ''.join(
        f'<li><a href="{project_path(other)}">{escape(other["title"])}</a></li>'
        for other in PROJECTS if other is not project
    )
    preview = ''
    if project.get('image'):
        preview = f"""
          <figure class="detail-image">
            <img src="/assets/{escape(project['image'])}" alt="{escape(project['imageAlt'])}" width="960" height="540" fetchpriority="high">
            <figcaption><span>Illustrative preview.</span> {escape(project['figure'])}</figcaption>
          </figure>"""
    schema = {
        '@type': 'CreativeWork', 'name': project['title'], 'description': project['description'],
        'author': {'@id': PERSON['@id']} if INDEXABLE else {'@type': 'Person', 'name': NAME},
        'keywords': project['tools'],
    }
    write(path, page(path, f'{project["title"]} | {NAME}', project['description'], 'Projects', f"""
    <div class="shell project-page">
      <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/projects/">Projects</a><span aria-hidden="true"> / </span><span aria-current="page">{title}</span></nav>
      <article>
        <header class="project-hero{" has-image" if preview else ""}">
          <div>
            <p class="eyebrow">{escape(project['discipline'])}</p>
            <h1>{title}</h1>
            <p class="page-intro">{escape(project['intro'])}</p>
            <dl class="project-facts">
              <div><dt>Context</dt><dd>{escape(project['place'])}</dd></div>
              <div><dt>Scope</dt><dd>{escape(project['status'])}</dd></div>
            </dl>
          </div>
          {preview}
        </header>
        <section class="project-block split-section">
          <h2>Research question</h2>
          <p>{escape(project['question'])}</p>
        </section>
        <section class="project-block split-section">
          <h2>Workflow</h2>
          <ol class="method-list">{workflow}</ol>
        </section>
        <section class="project-block split-section">
          <h2>Project output</h2>
          <div><p>{escape(project['output'])}</p><ul class="tools" aria-label="Methods and tools">{tool_tags}</ul></div>
        </section>
        <section class="project-block split-section" id="documents">
          <h2>Project documents</h2>
          <div>{supporting_documents(project['documents'], 'Project reports, maps and supporting files will be added here.')}</div>
        </section>
        {media_coverage(project)}
      </article>
      <nav class="project-block related" aria-label="Other projects"><h2>Other projects</h2><ul>{related}</ul></nav>
    </div>""", schema, project.get('image') or 'river-aerial.webp'))

about_description = 'Learn about Rahul Debnath’s geoinformatics education, GIS fieldwork, climate research and technical background.'
write('/about/', page('/about/', f'About Rahul Debnath | Geospatial Portfolio', about_description, 'About', f"""
    {about_hero()}
    <section class="shell section"><div class="section-heading"><h2>Expertise</h2></div>{expertise_cards()}</section>
    <div class="band">{education_section()}</div>""", {'@type': 'AboutPage', 'name': f'About {NAME}', 'mainEntity': PERSON}, PROFILE_IMAGE))

credentials_description = 'Training and credentials in GIS, satellite data, drone image processing and spatial computing.'
write('/credentials/', page('/credentials/', f'Credentials | {NAME}', credentials_description, 'Credentials', f"""
    <div class="shell section inner-page">
      <header class="page-heading">
        <h1>Education &amp; <span class="gradient-text">credentials</span></h1>
        <p class="page-intro">Academic training, professional experience and certificates in GIS, remote sensing and UAV image processing.</p>
      </header>
      {education_cards()}
      <section class="credential-group experience-documents">
        <h2>Experience documents</h2>
        {file_links([PROFILE['practice'][1]['documents'][0], PROFILE['practice'][2]['documents'][0]])}
      </section>
      {credential_groups()}
      <a class="text-link" href="/projects/">See how I apply these skills</a>
    </div>""", {'@type': 'CollectionPage', 'name': f'Credentials of {NAME}', 'about': PERSON}))

resume_description = 'View Rahul Debnath’s professional experience, education, geospatial capabilities, research and training.'
write('/resume/', page('/resume/', f'Résumé | {NAME}', resume_description, 'Résumé', f"""
    <div class="shell section inner-page resume-page">
      <header class="page-heading">
        <p class="eyebrow">Résumé</p>
        <h1>{NAME}</h1>
        <p class="page-intro">{escape(PROFILE['summary'])}</p>
        <div class="button-row"><a class="button button-mint" href="{RESUME_PDF}" download>Download résumé (PDF)</a><a class="text-link" href="mailto:{escape(CONTACT['email'])}">{escape(CONTACT['email'])}</a></div>
      </header>
      <section class="project-block editorial-split"><h2>Experience</h2>{experience_list(PROFILE['experience'])}</section>
      <section class="project-block editorial-split"><h2>Education</h2>{experience_list(PROFILE['education'])}</section>
      <section class="project-block"><h2>Capabilities</h2>{expertise_cards()}</section>
      <section class="project-block"><h2>Research &amp; selected work</h2>{publication_cards()}<a class="text-link section-link" href="/projects/">Browse project case studies</a></section>
      <section class="project-block"><h2>Credentials &amp; training</h2>{credential_groups('h3')}</section>
    </div>""", {'@type': 'ProfilePage', 'name': f'Résumé of {NAME}', 'mainEntity': PERSON}, PROFILE_IMAGE))

contact_description = 'Contact Rahul Debnath about geospatial research, GIS and remote sensing opportunities, or find his professional profiles.'
write('/contact/', page('/contact/', f'Contact Rahul Debnath | Geospatial Portfolio', contact_description, 'Contact', f"""
    {contact_area('h1')}""", {'@type': 'ContactPage', 'name': f'Contact {NAME}', 'mainEntity': PERSON}))

write('/404.html', page('', f'Page unavailable | {NAME}', 'The requested page could not be found.', '', """
    <section class="shell section inner-page">
      <p class="eyebrow">404</p>
      <h1>Page unavailable</h1>
      <p class="page-intro">Visit the home page or browse the project case studies.</p>
      <div class="button-row"><a class="button button-mint" href="/">Home page</a><a class="text-link" href="/projects/">Browse projects</a></div>
    </section>"""))

copytree(ASSETS, DIST / 'assets', dirs_exist_ok=True)
sitemap = DIST / 'sitemap.xml'
if INDEXABLE:
    entries = []
    portrait = xml_escape(f'{ORIGIN}/assets/{PROFILE_IMAGE}')
    for path in PAGES:
        image_entry = f'<image:image><image:loc>{portrait}</image:loc></image:image>' if path == '/' else ''
        entries.append(f'  <url><loc>{xml_escape(ORIGIN + path)}</loc>{image_entry}</url>\n')
    sitemap.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        + ''.join(entries) + '</urlset>\n', encoding='utf-8'
    )
    robots_txt = f'User-agent: *\nAllow: /\n\nSitemap: {ORIGIN}/sitemap.xml\n'
else:
    sitemap.unlink(missing_ok=True)
    robots_txt = 'User-agent: *\nDisallow: /\n'
(DIST / 'robots.txt').write_text(robots_txt, encoding='utf-8')
