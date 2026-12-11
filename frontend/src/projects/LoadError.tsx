import iconAlert from '../assets/icon-alert.svg';

/** Renders the banner shown when a project cannot be loaded, with a way to retry. */
export default function LoadError({
  httpStatus,
  onRetry,
}: {
  httpStatus: number | null;
  onRetry: () => void;
}) {
  const isUnreachable = httpStatus === null || httpStatus >= 500;
  return (
    <section className="error-banner" role="alert">
      <img src={iconAlert} alt="" />
      <div>
        <h1>
          {isUnreachable ? "Impossible de joindre l'API Orbit" : "L'API Orbit a renvoyé une erreur"}
        </h1>
        <p>
          {isUnreachable
            ? "La plateforme ne répond pas. Vérifie qu'elle est démarrée (make up), puis réessaie."
            : `Le projet n'a pas pu être chargé (erreur ${httpStatus}). Réessaie dans un instant.`}
        </p>
      </div>
      <button type="button" className="button button-secondary" onClick={onRetry}>
        Réessayer
      </button>
    </section>
  );
}
