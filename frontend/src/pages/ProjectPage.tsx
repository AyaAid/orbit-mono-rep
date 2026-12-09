import { Link, useParams } from 'react-router';

/** Renders the minimal page of a project, identified by the URL. */
export default function ProjectPage() {
  const { id } = useParams();
  return (
    <main className="page">
      <header className="page-header">
        <nav className="breadcrumb" aria-label="Fil d'Ariane">
          <Link to="/">Projets</Link>
          <span>/</span>
          <span aria-current="page">{id}</span>
        </nav>
        <h1>Projet créé</h1>
        <p>Identifiant : {id}</p>
      </header>
    </main>
  );
}
