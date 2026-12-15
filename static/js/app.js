(() => {
  const lang = window.TOOLBOX_LANG || 'ru';
  const text = (ru, en) => lang === 'ru' ? ru : en;
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

  const toast = (message) => {
    const node = $('[data-toast]');
    if (!node) return;
    node.textContent = message;
    node.classList.add('show');
    clearTimeout(toast.timer);
    toast.timer = setTimeout(() => node.classList.remove('show'), 2200);
  };

  const copyText = async (value) => {
    if (!value) return;
    try {
      await navigator.clipboard.writeText(value);
      toast(text('Скопировано', 'Copied to clipboard'));
    } catch {
      toast(text('Не удалось скопировать. Выделите текст вручную.', 'Copy failed. Please copy manually.'));
    }
  };

  // Shared page controls
  const year = $('[data-year]');
  if (year) year.textContent = new Date().getFullYear();
  const themeButton = $('[data-theme-toggle]');
  if (themeButton) {
    const savedTheme = localStorage.getItem('toolbox-theme');
    if (savedTheme) document.documentElement.dataset.theme = savedTheme;
    themeButton.addEventListener('click', () => {
      const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      document.documentElement.dataset.theme = next;
      localStorage.setItem('toolbox-theme', next);
    });
  }
  const mobileMenu = $('[data-mobile-menu]');
  if (mobileMenu) mobileMenu.addEventListener('click', () => $('.main-nav')?.classList.toggle('nav-open'));

  $$('[data-copy-target]').forEach(button => button.addEventListener('click', () => {
    const target = document.getElementById(button.dataset.copyTarget);
    if (target) copyText(target.value ?? target.textContent);
  }));
  $$('[data-clear-target]').forEach(button => button.addEventListener('click', () => {
    button.dataset.clearTarget.split(',').forEach(id => { const el = document.getElementById(id.trim()); if (el) el.value = ''; });
  }));
  $$('[data-copy-value]').forEach(button => button.addEventListener('click', () => {
    const kind = button.dataset.copyValue;
    const target = kind === 'rgb' ? $('[data-color-rgb]') : $('[data-color-hsl]');
    if (target) copyText(target.textContent);
  }));

  // Home page search and category filters
  const searchInput = $('[data-tool-search]');
  const cards = $$('[data-tool-card]');
  let activeCategory = 'all';
  const filterCards = () => {
    if (!cards.length) return;
    const query = (searchInput?.value || '').trim().toLocaleLowerCase();
    let visible = 0;
    cards.forEach(card => {
      const matchesQuery = !query || card.dataset.name.includes(query);
      const matchesCategory = activeCategory === 'all' || card.dataset.category === activeCategory;
      card.hidden = !(matchesQuery && matchesCategory);
      if (!card.hidden) visible++;
    });
    const empty = $('[data-empty-state]');
    if (empty) empty.hidden = visible !== 0;
  };
  searchInput?.addEventListener('input', filterCards);
  $('[data-search-form]')?.addEventListener('submit', event => { event.preventDefault(); filterCards(); document.getElementById('tools')?.scrollIntoView({behavior: 'smooth'}); });
  $$('[data-category]').forEach(button => button.addEventListener('click', () => {
    activeCategory = button.dataset.category;
    $$('[data-category]').forEach(item => item.classList.toggle('active', item === button));
    filterCards();
  }));

  // Word counter
  const wordInput = $('[data-word-input]');
  if (wordInput) {
    const update = () => {
      const value = wordInput.value;
      const words = value.trim() ? value.trim().split(/[\s\u00A0]+/u).filter(Boolean).length : 0;
      const sentences = value.trim() ? (value.match(/[.!?。！？]+(?=\s|$)/gu) || []).length : 0;
      const paragraphs = value.trim() ? value.trim().split(/\n\s*\n/u).filter(part => part.trim()).length : 0;
      const stats = {word_count: words, characters: value.length, characters_no_spaces: value.replace(/\s/gu, '').length, sentences, paragraphs};
      Object.entries(stats).forEach(([key, val]) => { const node = $(`[data-stat="${key}"]`); if (node) node.textContent = val.toLocaleString(); });
    };
    wordInput.addEventListener('input', update); update();
  }

  // Text case converter
  const caseInput = $('[data-case-input]');
  const caseOutput = $('[data-case-output]');
  $$('[data-case]').forEach(button => button.addEventListener('click', () => {
    if (!caseInput || !caseOutput) return;
    const value = caseInput.value;
    const mode = button.dataset.case;
    let result = value;
    if (mode === 'upper') result = value.toLocaleUpperCase();
    if (mode === 'lower') result = value.toLocaleLowerCase();
    if (mode === 'title') result = value.toLocaleLowerCase().replace(/(^|[\s([{])([\p{L}\p{N}])/gu, (_, prefix, char) => prefix + char.toLocaleUpperCase());
    if (mode === 'sentence') result = value.toLocaleLowerCase().replace(/(^\s*|[.!?]\s+)([\p{L}])/gu, (_, prefix, char) => prefix + char.toLocaleUpperCase());
    caseOutput.value = result;
  }));

  // JSON formatter
  const jsonInput = $('[data-json-input]');
  const jsonOutput = $('[data-json-output]');
  const jsonStatus = $('[data-json-status]');
  $$('[data-json-action]').forEach(button => button.addEventListener('click', () => {
    if (!jsonInput || !jsonOutput) return;
    try {
      const parsed = JSON.parse(jsonInput.value);
      if (button.dataset.jsonAction === 'format') jsonOutput.value = JSON.stringify(parsed, null, 2);
      else if (button.dataset.jsonAction === 'minify') jsonOutput.value = JSON.stringify(parsed);
      else jsonOutput.value = jsonInput.value;
      if (jsonStatus) { jsonStatus.textContent = text('✓ JSON корректен', '✓ Valid JSON'); jsonStatus.className = 'status-message success'; }
    } catch (error) {
      if (jsonStatus) { jsonStatus.textContent = `${text('Ошибка:', 'Error:')} ${error.message}`; jsonStatus.className = 'status-message error'; }
      if (button.dataset.jsonAction !== 'validate') jsonOutput.value = '';
    }
  }));

  // URL encode/decode
  const urlInput = $('[data-url-input]');
  const urlOutput = $('[data-url-output]');
  $$('[data-url-action]').forEach(button => button.addEventListener('click', () => {
    if (!urlInput || !urlOutput) return;
    try {
      urlOutput.value = button.dataset.urlAction === 'encode' ? encodeURIComponent(urlInput.value) : decodeURIComponent(urlInput.value);
    } catch { toast(text('Не удалось декодировать строку.', 'Could not decode this string.')); }
  }));

  // UTF-8 safe Base64
  const baseInput = $('[data-base-input]');
  const baseOutput = $('[data-base-output]');
  const baseStatus = $('[data-base-status]');
  $$('[data-base-action]').forEach(button => button.addEventListener('click', () => {
    if (!baseInput || !baseOutput) return;
    try {
      if (button.dataset.baseAction === 'encode') {
        const bytes = new TextEncoder().encode(baseInput.value);
        let binary = ''; bytes.forEach(byte => binary += String.fromCharCode(byte));
        baseOutput.value = btoa(binary);
      } else {
        const binary = atob(baseInput.value.trim());
        const bytes = Uint8Array.from(binary, char => char.charCodeAt(0));
        baseOutput.value = new TextDecoder('utf-8', {fatal: true}).decode(bytes);
      }
      if (baseStatus) { baseStatus.textContent = ''; baseStatus.className = 'status-message'; }
    } catch {
      if (baseStatus) { baseStatus.textContent = text('Некорректные данные Base64 или неверная кодировка.', 'Invalid Base64 data or text encoding.'); baseStatus.className = 'status-message error'; }
      baseOutput.value = '';
    }
  }));

  // Cryptographically strong password generator
  const passwordLength = $('[data-password-length]');
  const passwordValue = $('[data-length-value]');
  const passwordOutput = $('[data-password-output]');
  passwordLength?.addEventListener('input', () => { if (passwordValue) passwordValue.textContent = passwordLength.value; });
  $('[data-generate-password]')?.addEventListener('click', () => {
    const pools = [];
    if ($('[data-password-option="upper"]')?.checked) pools.push('ABCDEFGHJKLMNPQRSTUVWXYZ');
    if ($('[data-password-option="lower"]')?.checked) pools.push('abcdefghijkmnopqrstuvwxyz');
    if ($('[data-password-option="numbers"]')?.checked) pools.push('23456789');
    if ($('[data-password-option="symbols"]')?.checked) pools.push('!@#$%^&*()-_=+[]{}?');
    if (!pools.length) { toast(text('Выберите хотя бы один тип символов.', 'Select at least one character set.')); return; }
    const chars = pools.join('');
    const length = Number(passwordLength?.value || 16);
    const random = new Uint32Array(length + pools.length);
    crypto.getRandomValues(random);
    const result = pools.map((pool, index) => pool[random[index] % pool.length]);
    for (let i = result.length; i < length; i++) result.push(chars[random[i] % chars.length]);
    for (let i = result.length - 1; i > 0; i--) { const j = random[(length + pools.length - 1 - i) % random.length] % (i + 1); [result[i], result[j]] = [result[j], result[i]]; }
    if (passwordOutput) passwordOutput.value = result.join('');
  });
  if (passwordOutput) $('[data-generate-password]')?.click();

  // QR code is generated by the Python app in-memory; input is not persisted.
  const qrInput = $('[data-qr-input]');
  const qrStatus = $('[data-qr-status]');
  $('[data-generate-qr]')?.addEventListener('click', async () => {
    const value = qrInput?.value.trim();
    if (!value) { if (qrStatus) { qrStatus.textContent = text('Введите текст или ссылку.', 'Enter text or a URL.'); qrStatus.className = 'status-message error'; } return; }
    const button = $('[data-generate-qr]'); button.disabled = true; button.textContent = text('Создание...', 'Generating...');
    try {
      const response = await fetch('/api/qr', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({text: value})});
      if (!response.ok) { const data = await response.json(); throw new Error(data.error || 'Request failed'); }
      const blob = await response.blob(); const url = URL.createObjectURL(blob);
      const image = $('[data-qr-image]'); const download = $('[data-qr-download]');
      image.src = url; download.href = url; $('[data-qr-result]').hidden = false;
      if (qrStatus) { qrStatus.textContent = ''; qrStatus.className = 'status-message'; }
    } catch (error) { if (qrStatus) { qrStatus.textContent = error.message; qrStatus.className = 'status-message error'; } }
    finally { button.disabled = false; button.textContent = text('Сгенерировать', 'Generate'); }
  });

  // Image compressor. Upload is processed in memory by the Python backend, never written to disk.
  const imageFile = $('[data-image-file]');
  const fileInfo = $('[data-file-info]');
  const imageQuality = $('[data-image-quality]');
  imageQuality?.addEventListener('input', () => { const node = $('[data-quality-value]'); if (node) node.textContent = `${imageQuality.value}%`; });
  imageFile?.addEventListener('change', () => {
    const file = imageFile.files?.[0];
    if (!file) return;
    if (fileInfo) { fileInfo.hidden = false; fileInfo.textContent = `${file.name} · ${(file.size / 1024).toFixed(1)} KB`; }
    $('[data-image-result]').hidden = true;
  });
  $('[data-compress-image]')?.addEventListener('click', async () => {
    const file = imageFile?.files?.[0];
    const status = $('[data-image-status]');
    if (!file) { if (status) { status.textContent = text('Сначала выберите изображение.', 'Choose an image first.'); status.className = 'status-message error'; } return; }
    if (file.size > 10 * 1024 * 1024) { if (status) { status.textContent = text('Файл больше 10 МБ.', 'File is larger than 10 MB.'); status.className = 'status-message error'; } return; }
    const button = $('[data-compress-image]'); button.disabled = true; button.textContent = text('Обработка...', 'Processing...');
    const form = new FormData(); form.append('image', file); form.append('quality', imageQuality?.value || '75'); form.append('format', $('[data-image-format]')?.value || 'webp');
    try {
      const response = await fetch('/api/compress', {method: 'POST', body: form});
      if (!response.ok) { const data = await response.json(); throw new Error(data.error || 'Request failed'); }
      const blob = await response.blob(); const url = URL.createObjectURL(blob);
      const link = $('[data-image-download]'); link.href = url; link.download = response.headers.get('Content-Disposition')?.match(/filename="?([^";]+)"?/i)?.[1] || 'toolbox-compressed';
      const info = $('[data-image-result-info]');
      if (info) info.textContent = `${text('Исходный размер', 'Original size')}: ${(file.size / 1024).toFixed(1)} KB → ${text('Результат', 'Result')}: ${(blob.size / 1024).toFixed(1)} KB`;
      $('[data-image-result]').hidden = false;
      if (status) { status.textContent = ''; status.className = 'status-message'; }
    } catch (error) { if (status) { status.textContent = error.message; status.className = 'status-message error'; } }
    finally { button.disabled = false; button.textContent = text('Обработать', 'Process'); }
  });

  // HEX / RGB / HSL color converter
  const hexInput = $('[data-color-hex]');
  const colorPicker = $('[data-color-picker]');
  const colorPreview = $('[data-color-preview]');
  const rgbNode = $('[data-color-rgb]');
  const hslNode = $('[data-color-hsl]');
  const normalizeHex = value => {
    let hex = value.trim().replace(/^#/, '');
    if (/^[0-9a-f]{3}$/i.test(hex)) hex = hex.split('').map(char => char + char).join('');
    return /^[0-9a-f]{6}$/i.test(hex) ? `#${hex.toUpperCase()}` : null;
  };
  const rgbToHsl = (r, g, b) => {
    r /= 255; g /= 255; b /= 255;
    const max = Math.max(r, g, b), min = Math.min(r, g, b);
    let h = 0, s = 0, l = (max + min) / 2;
    if (max !== min) {
      const d = max - min;
      s = l > .5 ? d / (2 - max - min) : d / (max + min);
      switch (max) { case r: h = (g - b) / d + (g < b ? 6 : 0); break; case g: h = (b - r) / d + 2; break; default: h = (r - g) / d + 4; }
      h /= 6;
    }
    return `${Math.round(h * 360)}, ${Math.round(s * 100)}%, ${Math.round(l * 100)}%`;
  };
  const updateColor = (value, source) => {
    const hex = normalizeHex(value);
    const status = $('[data-color-status]');
    if (!hex) { if (status) { status.textContent = text('Введите корректный HEX-код, например #4F46E5.', 'Enter a valid HEX color, for example #4F46E5.'); status.className = 'status-message error'; } return; }
    const r = parseInt(hex.slice(1, 3), 16), g = parseInt(hex.slice(3, 5), 16), b = parseInt(hex.slice(5, 7), 16);
    if (hexInput && source !== 'hex') hexInput.value = hex;
    if (colorPicker && source !== 'picker') colorPicker.value = hex;
    if (colorPreview) colorPreview.style.background = hex;
    if (rgbNode) rgbNode.textContent = `${r}, ${g}, ${b}`;
    if (hslNode) hslNode.textContent = rgbToHsl(r, g, b);
    if (status) { status.textContent = ''; status.className = 'status-message'; }
  };
  hexInput?.addEventListener('input', () => updateColor(hexInput.value, 'hex'));
  colorPicker?.addEventListener('input', () => updateColor(colorPicker.value, 'picker'));
  if (hexInput) updateColor(hexInput.value, 'init');

  // UUID v4
  $('[data-generate-uuid]')?.addEventListener('click', () => {
    const quantityInput = $('[data-uuid-quantity]');
    const count = Math.max(1, Math.min(100, Number(quantityInput?.value || 1)));
    if (quantityInput) quantityInput.value = count;
    const output = $('[data-uuid-output]');
    if (output) output.value = Array.from({length: count}, () => crypto.randomUUID()).join('\n');
  });
  if ($('[data-uuid-output]')) $('[data-generate-uuid]')?.click();
})();
