import { useParams } from 'react-router';
import Page from '../components/ui/Page';
import PageHeader from '../components/ui/PageHeader';
import StatusBadge from '../components/ui/StatusBadge';
import DeploymentProgress from '../projects/DeploymentProgress';
import LoadError from '../projects/LoadError';
import ProjectDetails from '../projects/ProjectDetails';
import ProjectNotFound from '../projects/ProjectNotFound';
import StatusPanel from '../projects/StatusPanel';
import { useProject } from '../projects/useProject';
import type { Instance } from '../types/instance';
import styles from './ProjectPage.module.css';

function ProjectOverview({ project }: { project: Instance }) {
  return (
    <>
      <PageHeader
        title={project.name}
        breadcrumb={project.name}
        badge={<StatusBadge status={project.status} />}
      >
        {project.repository_url}
      </PageHeader>
      <DeploymentProgress project={project} />
      <StatusPanel project={project} />
      <ProjectDetails project={project} />
    </>
  );
}

function ProjectView({ id }: { id: string }) {
  const { state, retry } = useProject(id);
  return (
    <Page>
      {state.kind === 'loading' && <p className={styles.loading}>Chargement du projet…</p>}
      {state.kind === 'notFound' && <ProjectNotFound />}
      {state.kind === 'failedToLoad' && <LoadError httpStatus={state.httpStatus} onRetry={retry} />}
      {state.kind === 'loaded' && <ProjectOverview project={state.project} />}
    </Page>
  );
}

export default function ProjectPage() {
  const { id = '' } = useParams();
  return <ProjectView key={id} id={id} />;
}
