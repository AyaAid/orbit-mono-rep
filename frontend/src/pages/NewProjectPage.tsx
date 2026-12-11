import PipelinePanel from '../components/PipelinePanel';
import Page from '../components/ui/Page';
import PageHeader from '../components/ui/PageHeader';
import ProjectForm from '../projects/ProjectForm';
import styles from './NewProjectPage.module.css';

export default function NewProjectPage() {
  return (
    <Page>
      <PageHeader title="Déployer un dépôt" breadcrumb="Nouveau projet">
        Orbit clone le dépôt, construit l'image Docker et la déploie sur le cluster avec sa propre
        base PostgreSQL.
      </PageHeader>
      <div className={styles.layout}>
        <ProjectForm />
        <PipelinePanel />
      </div>
    </Page>
  );
}
