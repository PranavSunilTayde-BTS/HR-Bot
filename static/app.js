const form = document.querySelector('#ask-form');
const input = document.querySelector('#question');
const messages = document.querySelector('#messages');
const status = document.querySelector('#status');
const newChatButton = document.querySelector('#new-chat');
const themeToggle = document.querySelector('#theme-toggle');
const themeLabel = document.querySelector('#theme-label');
let chatGeneration = 0;
let activeRequest = null;

async function checkHealth() {
  try {
    const response = await fetch('/api/health');
    const data = await response.json();
    status.textContent = data.index_loaded ? 'Index ready' : 'Index unavailable';
    status.className = data.index_loaded ? 'status ready' : 'status';
  } catch (_) {
    status.textContent = 'Server unavailable';
  }
}

function addMessage(text, role, sources = [], usage = null) {
  const article = document.createElement('article');
  article.className = `message ${role}`;
  if (role === 'assistant') {
    renderAssistantMarkdown(article, text);
  } else {
    article.textContent = text;
  }

  if (sources.length) {
    const list = document.createElement('div');
    list.className = 'sources';
    list.textContent = 'Sources: ';
    sources.forEach((source, index) => {
      const sourceText = `${source.filename}, p. ${source.page}, ${source.section}`;
      list.append(document.createTextNode(index ? ' • ' : ''));
      const span = document.createElement('span');
      span.textContent = sourceText;
      list.append(span);
    });
    article.append(list);
  }

  if (usage && usage.total_tokens > 0) {
    const usageDiv = document.createElement('div');
    usageDiv.className = 'usage';
    usageDiv.textContent = `Tokens — Prompt: ${usage.prompt_tokens}, Completion: ${usage.completion_tokens}, Total: ${usage.total_tokens}`;
    article.append(usageDiv);
  }

  messages.append(article);
  messages.scrollTop = messages.scrollHeight;
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question) return;

  const requestGeneration = chatGeneration;
  addMessage(question, 'user');
  input.value = '';
  const button = form.querySelector('button');
  const controller = new AbortController();
  activeRequest = controller;
  button.disabled = true;
  button.textContent = 'Asking…';

  try {
    const response = await fetch('/api/ask', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({question}),
      signal: controller.signal
    });
    const data = await response.json();
    if (!response.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map(error => error.msg).join(', ')
        : (typeof data.detail === 'string' ? data.detail : 'Request failed');
      throw new Error(detail);
    }
    if (requestGeneration === chatGeneration) {
      addMessage(data.answer, 'assistant', data.sources || [], data.usage || null);
    }
  } catch (error) {
    if (error.name !== 'AbortError' && requestGeneration === chatGeneration) {
      addMessage(error.message, 'assistant');
    }
  } finally {
    if (requestGeneration === chatGeneration) {
      activeRequest = null;
      button.disabled = false;
      button.textContent = 'Ask';
    }
  }
});

newChatButton.addEventListener('click', () => {
  chatGeneration += 1;
  if (activeRequest) {
    activeRequest.abort();
    activeRequest = null;
  }

  messages.replaceChildren();
  const welcome = document.createElement('article');
  welcome.className = 'message assistant';
  welcome.textContent = 'Ask a question about the indexed HR policies.';
  messages.append(welcome);
  input.value = '';

  const askButton = form.querySelector('button');
  askButton.disabled = false;
  askButton.textContent = 'Ask';
  input.focus();
});

function appendInlineMarkdown(container, text) {
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  parts.forEach((part) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      const strong = document.createElement('strong');
      strong.textContent = part.slice(2, -2);
      container.append(strong);
    } else {
      container.append(document.createTextNode(part));
    }
  });
}

function renderAssistantMarkdown(container, markdown) {
  const lines = markdown.replace(/\r/g, '').split('\n');
  let paragraph = [];
  let list = null;
  let orderedCounter = 0;

  const flushParagraph = () => {
    if (!paragraph.length) return;
    const p = document.createElement('p');
    appendInlineMarkdown(p, paragraph.join(' ').trim());
    container.append(p);
    paragraph = [];
  };

  const flushList = () => {
    if (list) {
      container.append(list);
      list = null;
    }
    orderedCounter = 0;
  };

  lines.forEach((line) => {
    const trimmed = line.trim();
    if (!trimmed) {
      flushParagraph();
      flushList();
      return;
    }

    const heading = trimmed.match(/^#{1,3}\s+(.+)$/);
    if (heading) {
      flushParagraph();
      flushList();
      const h = document.createElement('h3');
      appendInlineMarkdown(h, heading[1]);
      container.append(h);
      return;
    }

    const bullet = trimmed.match(/^[-*]\s+(.+)$/);
    if (bullet) {
      flushParagraph();
      if (!list || list.tagName !== 'UL') {
        flushList();
        list = document.createElement('ul');
      }
      const li = document.createElement('li');
      appendInlineMarkdown(li, bullet[1]);
      list.append(li);
      return;
    }

    const numbered = trimmed.match(/^\d+[.)]\s+(.+)$/);
    if (numbered) {
      flushParagraph();
      if (!list || list.tagName !== 'OL') {
        flushList();
        list = document.createElement('ol');
      }
      const li = document.createElement('li');
      const sourceNumber = Number(trimmed.match(/^([0-9]+)[.)]/)[1]);
      orderedCounter = orderedCounter === 0 ? sourceNumber : orderedCounter + 1;
      li.value = orderedCounter;
      appendInlineMarkdown(li, numbered[1]);
      list.append(li);
      return;
    }

    flushList();
    paragraph.push(trimmed);
  });

  flushParagraph();
  flushList();
}

function activeTheme() {
  return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light';
}

function updateThemeControl(theme) {
  const dark = theme === 'dark';
  themeToggle.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
  themeToggle.setAttribute('aria-pressed', dark ? 'true' : 'false');
  themeToggle.title = dark ? 'Switch to light mode' : 'Switch to dark mode';
  themeLabel.textContent = dark ? 'Light' : 'Dark';
}

updateThemeControl(activeTheme());

themeToggle.addEventListener('click', () => {
  const theme = activeTheme() === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.theme = theme;
  try { localStorage.setItem('hr-bot-theme', theme); } catch (_) {}
  updateThemeControl(theme);
});

const systemTheme = window.matchMedia('(prefers-color-scheme: dark)');
const handleSystemTheme = (event) => {
  let saved = null;
  try { saved = localStorage.getItem('hr-bot-theme'); } catch (_) {}
  if (saved === null) {
    const theme = event.matches ? 'dark' : 'light';
    document.documentElement.dataset.theme = theme;
    updateThemeControl(theme);
  }
};
if (typeof systemTheme.addEventListener === 'function') {
  systemTheme.addEventListener('change', handleSystemTheme);
} else if (typeof systemTheme.addListener === 'function') {
  systemTheme.addListener(handleSystemTheme);
}

checkHealth();
