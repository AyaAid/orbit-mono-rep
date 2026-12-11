import { Link } from 'react-router';
import logo from '../../assets/logo-orbit.svg';
import Button from './Button';
import styles from './TopBar.module.css';

const DOCUMENTATION_URL = 'https://github.com/AyaAid/orbit-mono-rep/tree/main/docs';

export default function TopBar() {
  return (
    <header className={styles.topbar}>
      <Link className={styles.brand} to="/">
        <img src={logo} alt="" />
        Orbit
      </Link>
      <nav>
        <Link to="/">Projets</Link>
        <a href={DOCUMENTATION_URL} target="_blank" rel="noreferrer">
          Documentation
        </a>
      </nav>
      <span className={styles.environment}>minikube · paas.local</span>
      <Button to="/projects/new">Nouveau projet</Button>
    </header>
  );
}
