import Card from '../components/ui/Card';
import { classNames } from '../components/ui/classNames';
import type { Instance } from '../types/instance';
import styles from './ProjectDetails.module.css';

function DetailRow({
  label,
  value,
  placeholder = '—',
}: {
  label: string;
  value: string | null;
  placeholder?: string;
}) {
  return (
    <div className={classNames(styles.row, !value && styles.empty)}>
      <dt>{label}</dt>
      <dd className={value ? styles.monospace : undefined}>{value ?? placeholder}</dd>
    </div>
  );
}

function formatCreatedAt(createdAt: string): string {
  return new Date(createdAt).toLocaleString('fr-FR', { dateStyle: 'long', timeStyle: 'short' });
}

export default function ProjectDetails({ project }: { project: Instance }) {
  return (
    <Card className={styles.details}>
      <h2>Détails</h2>
      <dl>
        <DetailRow label="Identifiant" value={project.id} />
        <DetailRow label="Namespace" value={project.namespace} />
        <DetailRow label="Image" value={project.image} />
        <DetailRow
          label="URL publique"
          value={project.url}
          placeholder="Disponible au statut READY"
        />
        <DetailRow label="Créé le" value={formatCreatedAt(project.created_at)} />
      </dl>
    </Card>
  );
}
