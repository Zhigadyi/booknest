import { Link } from 'react-router-dom';
import { coverUrl } from '../../api/books';
import type { BookView } from '../../shared/types';
import { useAuth } from '../auth/AuthContext';
import { canManageCatalog } from '../auth/roles';

interface BookDetailsProps {
  book: BookView;
}

export function BookDetails({ book }: BookDetailsProps) {
  const { user } = useAuth();
  const cover = coverUrl(book.cover, 'L');
  return (
    <article className="book">
      <h1 className="book__title">{book.title}</h1>
      <figure className="book__figure">
        <div className={cover ? 'book__cover' : 'book__cover cover--empty'}>
          {cover ? <img className="cover__img" src={cover} alt={`Обложка: ${book.title}`} width={180} height={270} /> : <span className="cover__title">{book.title}</span>}
        </div>
      </figure>
      <div className="book__body">
        <section className="section">
          <h2 className="section__title">О книге</h2>
          <p>{book.description || 'Описание отсутствует.'}</p>
        </section>
        <section className="section">
          <h2 className="section__title">Сведения</h2>
          <dl className="book__facts">
            {book.facts.map((fact) => (
              <div className="book__fact" key={fact.label}>
                <dt>{fact.label}</dt>
                <dd>{fact.value}</dd>
              </div>
            ))}
          </dl>
        </section>
        {book.tags.length > 0 ? (
          <section className="section">
            <h2 className="section__title">Темы</h2>
            <ul className="tags">
              {book.tags.map((tag) => (
                <li className="tags__item" key={tag}>
                  {tag}
                </li>
              ))}
            </ul>
          </section>
        ) : null}
        {canManageCatalog(user) ? (
          <p>
            <Link className="button button--secondary" to={`/books/${encodeURIComponent(book.id)}/edit`}>
              Редактировать
            </Link>
          </p>
        ) : null}
      </div>
    </article>
  );
}
