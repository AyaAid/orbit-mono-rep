import { Link } from 'react-router';
import PipelinePanel from '../components/PipelinePanel';
import ProjectForm from '../projects/ProjectForm';

/** Renders the page used to deploy a new repository. */
export default function NewProjectPage() {
  return (
    <main className="page">
      <header className="page-header">
        <nav className="breadcrumb" aria-label="Fil d'Ariane">
          <Link to="/">Projets</Link>
          <span>/</span>
          <span aria-current="page">Nouveau projet</span>
        </nav>
        <h1>Déployer un dépôt</h1>
        <p>
          Orbit clone le dépôt, construit l'image Docker et la déploie sur le cluster avec sa propre
          base PostgreSQL.
        </p>
      </header>
      <div className="new-project">
        <ProjectForm />
        <PipelinePanel />
      </div>
    </main>
  );
}
