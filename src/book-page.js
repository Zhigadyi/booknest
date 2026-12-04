import { coverUrl, getBookDetails } from './api/books.js';
import { isAbortError } from './api/client.js';
import { errorMessage } from './lib/books.js';
import { button, cover, el, panel } from './ui/dom.js';

const content = document.querySelector('[data-ref="content"]');
const id = new URLSearchParams(location.search).get('id') ?? '';

// Состояние страницы: loading | success | error
let state = { status: 'loading', book: null, error: null };
let controller = null;

function bookView(book) {
  const article = el('article', 'book');
  article.append(el('h1', 'book__title', book.title));
  const figure = el('figure', 'book__figure');
  figure.append(cover(coverUrl(book.cover, 'L'), book.title, 'book__cover'), el('figcaption', 'card__meta', 'Обложка издания'));
  const body = el('div', 'book__body');

  const about = el('section', 'section');
  about.append(el('h2', 'section__title', 'О книге'));
  about.append(el('p', '', book.description || 'Описание отсутствует.'));

  const facts = el('dl', 'book__facts');
  const rows = [
    ['Автор', book.authors.join(', ') || 'Не указан'],
    ['Первая публикация', book.firstPublished || 'Неизвестно'],
    ['Рейтинг', book.rating ? `★ ${book.rating.average.toFixed(1)} (${book.rating.count})` : 'Нет оценок'],
  ];
  for (const [term, value] of rows) facts.append(el('dt', '', term), el('dd', '', value));
  if (/^\d{4}$/.test(book.firstPublished)) {
    const time = el('time', '', book.firstPublished);
    time.dateTime = book.firstPublished;
    facts.querySelectorAll('dd')[1].replaceChildren(time);
  }
  const factsSection = el('section', 'section');
  factsSection.append(el('h2', 'section__title', 'Сведения'), facts);
  body.append(about, factsSection);

  if (book.subjects.length) {
    const tags = el('ul', 'tags');
    tags.append(...book.subjects.map((subject) => el('li', 'tags__item', subject)));
    const subjects = el('section', 'section');
    subjects.append(el('h2', 'section__title', 'Темы'), tags);
    body.append(subjects);
  }
  article.append(figure, body);
  return article;
}

// Единственная функция, которая меняет DOM страницы
function render() {
  content.dataset.status = state.status;
  if (state.status === 'loading') content.replaceChildren(panel('status', 'Загрузка…', 'Получаем данные о книге'));
  else if (state.status === 'error') {
    const { title, hint } = errorMessage(state.error);
    const box = panel('alert', title, hint);
    if (state.error.status !== 404) box.append(button('Повторить', 'retry'));
    const back = el('a', '', '← Вернуться в каталог');
    back.href = 'index.html';
    box.append(back);
    content.replaceChildren(box);
    document.title = 'Книга не найдена — BookNest';
  } else {
    content.replaceChildren(bookView(state.book));
    document.title = `${state.book.title} — BookNest`;
  }
}

async function load() {
  controller?.abort();
  const mine = new AbortController();
  controller = mine;
  state = { status: 'loading', book: null, error: null };
  render();
  try {
    const book = await getBookDetails(id, { signal: mine.signal });
    if (controller === mine) state = { status: 'success', book, error: null };
  } catch (error) {
    if (isAbortError(error) || controller !== mine) return;
    state = { status: 'error', book: null, error };
  } finally {
    if (controller === mine) render();
  }
}

content.addEventListener('click', (event) => {
  if (event.target.closest('[data-action="retry"]')) load();
});
load();
