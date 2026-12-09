import StatusBadge from './StatusBadge';

const STEPS = [
  { status: 'QUEUED', description: "Le projet est enregistré, l'API répond tout de suite." },
  { status: 'BUILDING', description: 'Clone du dépôt, docker build, push vers le registry.' },
  { status: 'DEPLOYING', description: 'Namespace, Secret et PostgreSQL dédiés.' },
  { status: 'STARTING', description: 'Attente que la base et le backend soient prêts.' },
  { status: 'READY', description: 'Ton app est en ligne sur https://<id>.paas.local.' },
] as const;

/** Explains the deployment steps that follow a project creation. */
export default function PipelinePanel() {
  return (
    <aside className="card pipeline">
      <h2>Ce que fait Orbit ensuite</h2>
      <ol>
        {STEPS.map(({ status, description }) => (
          <li key={status}>
            <StatusBadge status={status} />
            <p>{description}</p>
          </li>
        ))}
      </ol>
    </aside>
  );
}
