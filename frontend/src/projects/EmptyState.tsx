import illustration from '../assets/illustration-orbit.svg';
import Button from '../components/ui/Button';
import styles from './EmptyState.module.css';

export default function EmptyState() {
  return (
    <section className={styles.empty}>
      <img src={illustration} alt="" width={72} height={72} />
      <h2>Aucun projet pour l’instant</h2>
      <p>Colle l’adresse d’un dépôt Git qui contient un Dockerfile, et Orbit le met en ligne.</p>
      <Button to="/projects/new">Déployer un dépôt</Button>
    </section>
  );
}
