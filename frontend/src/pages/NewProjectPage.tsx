import PipelinePanel from '../components/PipelinePanel';
import Page from '../components/ui/Page';
import PageHeader from '../components/ui/PageHeader';
import ProjectForm from '../projects/ProjectForm';
import styles from './NewProjectPage.module.css';

export default function NewProjectPage() {
  return (
    <Page>
      <PageHeader title="Déployer un dépôt" breadcrumb="Nouveau projet">
        Choisis le dépôt Git à mettre en ligne. Orbit le construit et le lance sur le cluster, avec
        sa propre base PostgreSQL.
      </PageHeader>
      <div className={styles.layout}>
        <ProjectForm />
        <PipelinePanel />
      </div>
    </Page>
  );
}
