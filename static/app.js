const form = document.querySelector('#ask-form');
const input = document.querySelector('#question');
const messages = document.querySelector('#messages');
const status = document.querySelector('#status');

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

  addMessage(question, 'user');
  input.value = '';
  const button = form.querySelector('button');
  button.disabled = true;
  button.textContent = 'Asking…';

  try {
    const response = await fetch('/api/ask', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({question})
    });
    const data = await response.json();
    if (!response.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map(error => error.msg).join(', ')
        : (typeof data.detail === 'string' ? data.detail : 'Request failed');
      throw new Error(detail);
    }
    addMessage(data.answer, 'assistant', data.sources || [], data.usage || null);
  } catch (error) {
    addMessage(error.message, 'assistant');
  } finally {
    button.disabled = false;
    button.textContent = 'Ask';
  }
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

checkHealth();
