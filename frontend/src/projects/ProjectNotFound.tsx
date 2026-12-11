import { Link } from 'react-router';

/** Renders the message shown when no project matches the URL. */
export default function ProjectNotFound() {
  return (
    <section className="card not-found">
      <p className="not-found-code">404</p>
      <h1>Projet introuvable</h1>
      <p className="not-found-message">
        Aucun projet ne correspond à cet identifiant. Il a peut-être été créé depuis un autre
        navigateur ou supprimé.
      </p>
      <Link className="button button-secondary" to="/">
        Retour aux projets
      </Link>
    </section>
  );
}
