// Создание элементов: текст только через textContent
export function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

export function button(label, action, className = 'button') {
  const node = el('button', className, label);
  node.type = 'button';
  node.dataset.action = action;
  return node;
}

export function panel(role, title, hint) {
  const box = el('div', 'empty');
  box.setAttribute('role', role);
  box.append(el('p', 'empty__title', title));
  if (hint) box.append(el('p', 'empty__hint', hint));
  return box;
}

export function cover(url, alt, className) {
  const wrap = el('div', className);
  if (url) {
    const img = document.createElement('img');
    img.src = url;
    img.alt = alt;
    img.width = 180;
    img.height = 270;
    img.loading = 'lazy';
    img.className = 'cover__img';
    wrap.append(img);
  } else {
    wrap.classList.add('cover--empty');
    wrap.append(el('span', 'cover__title', alt));
  }
  return wrap;
}
