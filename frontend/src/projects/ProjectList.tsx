import ProjectRow from '../components/ui/ProjectRow';
import { formatElapsedTime } from './elapsedTime';
import type { KnownProject } from './knownProjects';
import styles from './ProjectList.module.css';

export default function ProjectList({ projects, now }: { projects: KnownProject[]; now: number }) {
  return (
    <section className={styles.list}>
      <h2>{projects.length === 1 ? '1 projet' : `${projects.length} projets`}</h2>
      {projects.map((project) => (
        <ProjectRow
          key={project.id}
          to={`/projects/${encodeURIComponent(project.id)}`}
          name={project.name}
          repositoryUrl={project.repositoryUrl}
          status={project.status}
          date={formatElapsedTime(project.createdAt, now)}
        />
      ))}
    </section>
  );
}
