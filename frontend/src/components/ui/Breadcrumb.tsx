import { Link } from 'react-router';
import styles from './Breadcrumb.module.css';

export default function Breadcrumb({ current }: { current: string }) {
  return (
    <nav className={styles.breadcrumb} aria-label="Fil d'Ariane">
      <Link to="/">Projets</Link>
      <span>/</span>
      <span aria-current="page">{current}</span>
    </nav>
  );
}
