import Card from './ui/Card';
import StatusBadge from './ui/StatusBadge';
import styles from './PipelinePanel.module.css';

const STEPS = [
  { status: 'QUEUED', description: 'Le projet est créé et attend son tour.' },
  { status: 'BUILDING', description: "Le dépôt est cloné et l'image Docker construite." },
  {
    status: 'DEPLOYING',
    description: 'Le namespace, le déploiement et le service sont créés sur le cluster.',
  },
  { status: 'STARTING', description: "On attend que la base et l'app répondent." },
  {
    status: 'READY',
    description: "L'app est en ligne sur http://localhost:<port>.",
  },
] as const;

export default function PipelinePanel() {
  return (
    <Card as="aside" className={styles.panel}>
      <h2>Les étapes du déploiement</h2>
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
