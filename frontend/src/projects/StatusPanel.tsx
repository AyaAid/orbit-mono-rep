import iconClock from '../assets/icon-clock.svg';
import iconExternal from '../assets/icon-external.svg';
import iconFailed from '../assets/icon-failed.svg';
import iconSuccess from '../assets/icon-success.svg';
import Button from '../components/ui/Button';
import { classNames } from '../components/ui/classNames';
import type { Instance } from '../types/instance';
import { failedStep } from './deployment';
import styles from './StatusPanel.module.css';

function failureAdvice(error: string | null): string {
  if (error?.includes('Dockerfile')) {
    return 'Ajoute un Dockerfile à la racine du dépôt, puis crée un nouveau projet.';
  }
  return "Corrige l'erreur dans le dépôt, puis crée un nouveau projet.";
}

function PendingPanel() {
  return (
    <section className={classNames(styles.panel, styles.pending)}>
      <img src={iconClock} alt="" />
      <div className={styles.content}>
        <h2>Déploiement en cours</h2>
        <p>
          L'adresse de l'app s'affichera ici une fois le déploiement terminé. Tu peux fermer cette
          page sans l'interrompre.
        </p>
      </div>
    </section>
  );
}

function ReadyPanel({ url }: { url: string | null }) {
  return (
    <section className={classNames(styles.panel, styles.ready)}>
      <img src={iconSuccess} alt="" />
      <div className={styles.content}>
        <h2>Ton application est en ligne</h2>
        {url && (
          <a className={styles.publicUrl} href={url} target="_blank" rel="noreferrer">
            <span>{url}</span>
            <img src={iconExternal} alt="" />
          </a>
        )}
      </div>
      {url && (
        <Button href={url} target="_blank" rel="noreferrer">
          Ouvrir l'application
        </Button>
      )}
    </section>
  );
}

function FailedPanel({ project }: { project: Instance }) {
  const { error } = project;
  const step = failedStep(project);

  function copyError(): void {
    if (error) void navigator.clipboard.writeText(error);
  }

  return (
    <section className={classNames(styles.panel, styles.failed)} role="alert">
      <img src={iconFailed} alt="" />
      <div className={styles.content}>
        <h2>Le déploiement a échoué{step && ` à l'étape ${step}`}</h2>
        {error && <p className={styles.errorMessage}>{error}</p>}
        <p className={styles.advice}>{failureAdvice(error)}</p>
        <div className={styles.actions}>
          <Button to="/projects/new">Créer un nouveau projet</Button>
          {error && (
            <Button variant="secondary" onClick={copyError}>
              Copier l'erreur
            </Button>
          )}
        </div>
      </div>
    </section>
  );
}

export default function StatusPanel({ project }: { project: Instance }) {
  if (project.status === 'READY') return <ReadyPanel url={project.url} />;
  if (project.status === 'FAILED') return <FailedPanel project={project} />;
  return <PendingPanel />;
}
