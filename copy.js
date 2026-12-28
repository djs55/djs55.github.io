for (const snippet of document.querySelectorAll('article [data-copy]')) {
  if (!navigator.clipboard?.writeText) break;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'copy';
  button.title = 'Copy ' + snippet.dataset.copy;
  button.setAttribute('aria-label', button.title);
  button.innerHTML = `<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"
      fill="none" stroke="currentColor" stroke-width="1.6">
    <rect x="7" y="7" width="11" height="11" rx="2"/>
    <path d="M4 13H3a1 1 0 0 1-1-1V4a2 2 0 0 1 2-2h8a1 1 0 0 1 1 1v1"/>
  </svg><span role="status"></span>`;
  if (snippet.matches('pre')) {
    const row = document.createElement('div');
    row.className = 'copy-row';
    snippet.before(row);
    row.append(snippet, button);
  } else {
    snippet.after(button);
  }

  const status = button.querySelector('span');
  let timer;
  button.onclick = async () => {
    const text = snippet.textContent.replace(/^\$ /, '').replace(/\n$/, '');
    try {
      await navigator.clipboard.writeText(text);
      status.textContent = 'Copied!';
    } catch {
      status.textContent = 'Copy failed';
    }
    clearTimeout(timer);
    timer = setTimeout(() => { status.textContent = ''; }, 2000);
  };
}
