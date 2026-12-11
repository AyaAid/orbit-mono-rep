import { Link } from 'react-router';
import iconClock from '../assets/icon-clock.svg';
import iconExternal from '../assets/icon-external.svg';
import iconFailed from '../assets/icon-failed.svg';
import iconSuccess from '../assets/icon-success.svg';
import type { Project } from '../types/project';
import { failedStep } from './deployment';

/** Returns the advice shown under the error of a failed deployment. */
function failureAdvice(error: string | null): string {
  if (error?.includes('Dockerfile')) {
    return 'Ajoute un Dockerfile à la racine du dépôt, puis crée un nouveau projet.';
  }
  return "Corrige l'erreur dans le dépôt, puis crée un nouveau projet.";
}

/** Tells the user the deployment is still running. */
function PendingPanel() {
  return (
    <section className="status-panel status-panel-pending">
      <img src={iconClock} alt="" />
      <div className="status-panel-content">
        <h2>Déploiement en cours</h2>
        <p>
          L'URL publique s'affichera ici dès que le projet sera READY. Tu peux quitter la page : le
          déploiement continue.
        </p>
      </div>
    </section>
  );
}

/** Gives access to the deployed application. */
function ReadyPanel({ url }: { url: string | null }) {
  return (
    <section className="status-panel status-panel-ready">
      <img src={iconSuccess} alt="" />
      <div className="status-panel-content">
        <h2>Ton application est en ligne</h2>
        {url && (
          <a className="public-url" href={url} target="_blank" rel="noreferrer">
            <span>{url}</span>
            <img src={iconExternal} alt="" />
          </a>
        )}
      </div>
      {url && (
        <a className="button button-primary" href={url} target="_blank" rel="noreferrer">
          Ouvrir l'application
        </a>
      )}
    </section>
  );
}

/** Shows why the deployment failed and what to do next. */
function FailedPanel({ project }: { project: Project }) {
  const { error } = project;

  /** Puts the error message in the clipboard. */
  function copyError(): void {
    if (error) void navigator.clipboard.writeText(error);
  }

  return (
    <section className="status-panel status-panel-failed" role="alert">
      <img src={iconFailed} alt="" />
      <div className="status-panel-content">
        <h2>Le déploiement a échoué à l'étape {failedStep(project)}</h2>
        {error && <p className="error-message">{error}</p>}
        <p className="failure-advice">{failureAdvice(error)}</p>
        <div className="status-panel-actions">
          <Link className="button button-primary" to="/projects/new">
            Créer un nouveau projet
          </Link>
          {error && (
            <button type="button" className="button button-secondary" onClick={copyError}>
              Copier l'erreur
            </button>
          )}
        </div>
      </div>
    </section>
  );
}

/** Renders the panel matching the status of a project. */
export default function StatusPanel({ project }: { project: Project }) {
  if (project.status === 'READY') return <ReadyPanel url={project.url} />;
  if (project.status === 'FAILED') return <FailedPanel project={project} />;
  return <PendingPanel />;
}
