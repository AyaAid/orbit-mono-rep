import Button from '../components/ui/Button';
import Page from '../components/ui/Page';
import PageHeader from '../components/ui/PageHeader';
import EmptyState from '../projects/EmptyState';
import LoadError from '../projects/LoadError';
import ProjectList from '../projects/ProjectList';
import { useKnownProjects } from '../projects/useKnownProjects';
import styles from './HomePage.module.css';

export default function HomePage() {
  const { projects, failure, now, retry } = useKnownProjects();
  const hasProjects = projects.length > 0;
  return (
    <Page>
      {failure && <LoadError httpStatus={failure.httpStatus} onRetry={retry} subject="projects" />}
      <div className={styles.heading}>
        <PageHeader title="Projets">Les applications déployées depuis un dépôt Git.</PageHeader>
        {hasProjects && <Button to="/projects/new">Nouveau projet</Button>}
      </div>
      {hasProjects ? <ProjectList projects={projects} now={now} /> : <EmptyState />}
    </Page>
  );
}
