import { Link } from 'react-router';
import logo from '../assets/logo-orbit.svg';

const DOCUMENTATION_URL = 'https://github.com/AyaAid/orbit-mono-rep/tree/main/docs';

/** Renders the global navigation bar. */
export default function TopBar() {
  return (
    <header className="topbar">
      <Link className="brand" to="/">
        <img src={logo} alt="" />
        Orbit
      </Link>
      <nav>
        <Link to="/">Projets</Link>
        <a href={DOCUMENTATION_URL} target="_blank" rel="noreferrer">
          Documentation
        </a>
      </nav>
      <span className="environment">minikube · paas.local</span>
      <Link className="button button-primary" to="/projects/new">
        Nouveau projet
      </Link>
    </header>
  );
}
