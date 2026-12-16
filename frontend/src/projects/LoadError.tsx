import AlertBanner from '../components/ui/AlertBanner';
import Button from '../components/ui/Button';

export default function LoadError({
  httpStatus,
  onRetry,
  subject = 'project',
}: {
  httpStatus: number | null;
  onRetry: () => void;
  subject?: 'project' | 'projects';
}) {
  const isUnreachable = httpStatus === null || httpStatus >= 500;
  return (
    <AlertBanner
      title={
        isUnreachable ? "Impossible de joindre l'API Orbit" : "L'API Orbit a renvoyé une erreur"
      }
      action={
        <Button variant="secondary" onClick={onRetry}>
          Réessayer
        </Button>
      }
    >
      {isUnreachable
        ? "La plateforme ne répond pas. Vérifie qu'elle est démarrée (make up), puis réessaie."
        : `${subject === 'project' ? "Le projet n'a pas pu être chargé" : "Les projets n'ont pas pu être chargés"} (erreur ${httpStatus}). Réessaie dans un instant.`}
    </AlertBanner>
  );
}
