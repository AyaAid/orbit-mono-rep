import Card from './ui/Card';
import StatusBadge from './ui/StatusBadge';
import styles from './PipelinePanel.module.css';

const STEPS = [
  { status: 'QUEUED', description: "Le projet est enregistré, l'API répond tout de suite." },
  { status: 'BUILDING', description: 'Clone du dépôt, docker build, push vers le registry.' },
  { status: 'DEPLOYING', description: 'Namespace, Secret et PostgreSQL dédiés.' },
  { status: 'STARTING', description: 'Attente que la base et le backend soient prêts.' },
  { status: 'READY', description: 'Ton app est en ligne sur https://<id>.paas.local.' },
] as const;

export default function PipelinePanel() {
  return (
    <Card as="aside" className={styles.panel}>
      <h2>Ce que fait Orbit ensuite</h2>
      <ol>
        {STEPS.map(({ status, description }) => (
          <li key={status}>
            <StatusBadge status={status} />
            <p>{description}</p>
          </li>
        ))}
      </ol>
    </Card>
  );
}
