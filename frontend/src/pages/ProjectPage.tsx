import { Link, useParams } from 'react-router';
import StatusBadge from '../components/StatusBadge';
import DeploymentProgress from '../projects/DeploymentProgress';
import LoadError from '../projects/LoadError';
import ProjectDetails from '../projects/ProjectDetails';
import ProjectNotFound from '../projects/ProjectNotFound';
import StatusPanel from '../projects/StatusPanel';
import { useProject } from '../projects/useProject';
import type { Project } from '../types/project';

/** Renders the header, progress, status and details of a loaded project. */
function ProjectOverview({ project }: { project: Project }) {
  return (
    <>
      <header className="page-header project-header">
        <nav className="breadcrumb" aria-label="Fil d'Ariane">
          <Link to="/">Projets</Link>
          <span>/</span>
          <span aria-current="page">{project.name}</span>
        </nav>
        <div className="title-row">
          <h1>{project.name}</h1>
          <StatusBadge status={project.status} />
        </div>
        <p>{project.repository_url}</p>
      </header>
      <DeploymentProgress project={project} />
      <StatusPanel project={project} />
      <ProjectDetails project={project} />
    </>
  );
}

/** Loads a project and renders the view matching the result. */
function ProjectView({ id }: { id: string }) {
  const { state, retry } = useProject(id);
  return (
    <main className="page">
      {state.kind === 'loading' && <p className="loading">Chargement du projet…</p>}
      {state.kind === 'notFound' && <ProjectNotFound />}
      {state.kind === 'failedToLoad' && <LoadError httpStatus={state.httpStatus} onRetry={retry} />}
      {state.kind === 'loaded' && <ProjectOverview project={state.project} />}
    </main>
  );
}

/** Renders the page of the project identified by the URL. */
export default function ProjectPage() {
  const { id = '' } = useParams();
  return <ProjectView key={id} id={id} />;
}
