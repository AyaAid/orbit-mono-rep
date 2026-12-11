import type { Project } from '../types/project';

/** Renders one labelled value, greyed out with a placeholder when it is missing. */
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
    <div className={value ? 'detail-row' : 'detail-row detail-row-empty'}>
      <dt>{label}</dt>
      <dd className={value ? 'monospace' : undefined}>{value ?? placeholder}</dd>
    </div>
  );
}

/** Renders the technical information of a project. */
export default function ProjectDetails({ project }: { project: Project }) {
  const namespace = project.status === 'FAILED' ? null : `project-${project.id}`;
  return (
    <section className="card details">
      <h2>Détails</h2>
      <dl>
        <DetailRow label="Identifiant" value={project.id} />
        <DetailRow label="Namespace" value={namespace} />
        <DetailRow label="Image" value={project.image} />
        <DetailRow
          label="URL publique"
          value={project.url}
          placeholder="Disponible au statut READY"
        />
        <DetailRow label="Créé le" value={null} />
      </dl>
    </section>
  );
}
