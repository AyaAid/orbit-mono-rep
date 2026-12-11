import Button from '../components/ui/Button';
import Card from '../components/ui/Card';
import styles from './ProjectNotFound.module.css';

export default function ProjectNotFound() {
  return (
    <Card className={styles.notFound}>
      <p className={styles.code}>404</p>
      <h1>Projet introuvable</h1>
      <p className={styles.message}>
        Aucun projet ne correspond à cet identifiant. Il a peut-être été créé depuis un autre
        navigateur ou supprimé.
      </p>
      <Button variant="secondary" className={styles.back} to="/">
        Retour aux projets
      </Button>
    </Card>
  );
}
