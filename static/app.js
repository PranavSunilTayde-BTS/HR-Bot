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
  article.textContent = text;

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
  }
});

checkHealth();
