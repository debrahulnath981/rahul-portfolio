const masthead = document.querySelector('.masthead');
const menuToggle = document.querySelector('.menu-toggle');
const navigation = document.querySelector('.main-nav');
const groups = [...navigation.querySelectorAll('.nav-group')];
const compact = window.matchMedia('(max-width: 62rem)');

function setMenu(open) {
  navigation.classList.toggle('is-open', open);
  menuToggle.setAttribute('aria-expanded', String(open));
}

function closeGroups(except) {
  groups.forEach(group => {
    if (group !== except) group.open = false;
  });
}

masthead.classList.add('menu-ready');
menuToggle.addEventListener('click', () => {
  const open = menuToggle.getAttribute('aria-expanded') === 'false';
  setMenu(open);
  if (!open) closeGroups();
});

groups.forEach(group => {
  group.querySelector('summary').addEventListener('click', () => {
    if (!group.open) closeGroups(group);
  });
});

navigation.addEventListener('click', event => {
  const link = event.target.closest('a');
  if (!link) return;
  closeGroups();
  setMenu(false);
  const target = new URL(link.href);
  if (target.pathname === location.pathname && target.search === location.search && target.hash) {
    const section = document.getElementById(target.hash.slice(1));
    if (section) {
      section.setAttribute('tabindex', '-1');
      section.focus({preventScroll: true});
    }
  }
});

document.addEventListener('click', event => {
  if (masthead.contains(event.target)) return;
  closeGroups();
  setMenu(false);
});

document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  const activeGroup = groups.find(group => group.open && group.contains(document.activeElement));
  if (activeGroup) {
    activeGroup.open = false;
    activeGroup.querySelector('summary').focus();
  } else if (compact.matches && navigation.classList.contains('is-open')) {
    closeGroups();
    setMenu(false);
    menuToggle.focus();
  } else {
    closeGroups();
  }
});

compact.addEventListener('change', () => {
  closeGroups();
  setMenu(false);
});

function highlightSection() {
  const homePath = document.body.dataset.siteRoot;
  if (location.pathname !== homePath) return;
  const target = location.hash || '#about';
  navigation.querySelectorAll('a').forEach(link => {
    if (link.pathname !== homePath || !link.hash) return;
    if (link.hash === target) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
}

window.addEventListener('hashchange', highlightSection);
highlightSection();

const ticker = document.querySelector('[data-update-ticker]');
if (ticker) {
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const track = ticker.querySelector('.updates-track');
  const list = track.querySelector('.updates-list');
  const toggle = ticker.querySelector('.updates-toggle');
  const copy = list.cloneNode(true);
  copy.classList.add('updates-copy');
  copy.setAttribute('aria-hidden', 'true');
  copy.querySelectorAll('a').forEach(link => { link.tabIndex = -1; });
  track.append(copy);

  function setTickerMotion() {
    ticker.classList.toggle('is-moving', !motion.matches);
    toggle.hidden = motion.matches;
    if (!motion.matches && !ticker.classList.contains('is-paused')) {
      track.style.setProperty('--updates-duration', `${Math.max(10, list.offsetWidth / 34)}s`);
    }
  }

  toggle.addEventListener('click', () => {
    const paused = ticker.classList.toggle('is-paused');
    toggle.textContent = paused ? 'Play updates' : 'Pause updates';
    setTickerMotion();
  });
  motion.addEventListener('change', setTickerMotion);
  setTickerMotion();
}

const category = document.getElementById('project-category');
if (category) {
  const cards = [...document.querySelectorAll('#project-index [data-category]')];
  const status = document.querySelector('.filter-count');
  category.parentElement.hidden = false;

  function filterCards() {
    let visible = 0;
    cards.forEach(card => {
      card.hidden = Boolean(category.value && card.dataset.category !== category.value);
      if (!card.hidden) visible += 1;
    });
    status.textContent = visible === 1 ? '1 project' : `${visible} projects`;
  }

  function syncCategory() {
    const requested = new URL(location.href).searchParams.get('category');
    category.value = [...category.options].some(option => option.value === requested) ? requested : '';
    filterCards();
  }

  category.addEventListener('change', () => {
    const url = new URL(location.href);
    if (category.value) url.searchParams.set('category', category.value);
    else url.searchParams.delete('category');
    history.replaceState(null, '', url);
    filterCards();
  });

  window.addEventListener('popstate', syncCategory);
  syncCategory();
}

const drawer = document.getElementById('message-drawer');
if (drawer && typeof drawer.showModal === 'function') {
  let opener;
  for (const trigger of document.querySelectorAll('[data-open-message]')) {
    trigger.addEventListener('click', event => {
      event.preventDefault();
      closeGroups();
      setMenu(false);
      opener = trigger;
      drawer.showModal();
      drawer.querySelector('[data-close-message]').focus();
    });
  }
  drawer.querySelector('[data-close-message]').addEventListener('click', () => drawer.close());
  drawer.addEventListener('close', () => opener?.focus());
}

for (const link of document.querySelectorAll('[data-contact-topic]')) {
  link.addEventListener('click', event => {
    const topic = document.getElementById('contact-topic');
    if (!topic) return;
    event.preventDefault();
    topic.value = link.dataset.contactTopic;
    topic.focus({preventScroll: true});
    document.getElementById('contact-form').scrollIntoView();
  });
}

for (const form of document.querySelectorAll('.message-form')) {
  const receipt = document.getElementById(form.dataset.receipt);
  const status = form.nextElementSibling;
  const requestId = form.elements.namedItem('request_id');

  form.addEventListener('input', () => {
    requestId.value = '';
  });

  form.addEventListener('submit', () => {
    requestId.value ||= crypto.randomUUID();
    form.target = receipt.name;
    receipt.hidden = false;
    status.textContent = 'Sending your message…';
    status.hidden = false;
    receipt.scrollIntoView({ block: 'nearest' });
  });

  receipt.addEventListener('load', () => {
    if (!receipt.hidden) status.hidden = true;
  });
}
