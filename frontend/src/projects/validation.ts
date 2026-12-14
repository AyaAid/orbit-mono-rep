import type { CreateInstanceRequest, FieldErrors } from '../types/instance';

export interface ProjectFormValues {
  name: string;
  repositoryUrl: string;
  port: string;
}

const NAME_PATTERN = /^[a-z0-9-]+$/;
const NAME_MAX_LENGTH = 63;
const MAX_PORT = 65535;

function nameError(name: string): string | undefined {
  if (!name) return 'Le nom du projet est obligatoire.';
  if (!NAME_PATTERN.test(name)) {
    return 'Uniquement des minuscules, chiffres et tirets (ex. boutique-api).';
  }
  if (name.length > NAME_MAX_LENGTH) return `${NAME_MAX_LENGTH} caractères maximum.`;
  return undefined;
}

function repositoryUrlError(repositoryUrl: string): string | undefined {
  if (!repositoryUrl) return 'L’URL du dépôt est obligatoire.';
  if (!/^https?:\/\//i.test(repositoryUrl)) {
    return 'Schéma non supporté : utilise une URL Git en http(s).';
  }
  if (!URL.canParse(repositoryUrl)) return 'Cette URL n’est pas valide.';
  return undefined;
}

function portError(port: string): string | undefined {
  if (!port) return undefined;
  const value = Number(port);
  if (Number.isInteger(value) && value >= 1 && value <= MAX_PORT) return undefined;
  return `Le port doit être un nombre entier entre 1 et ${MAX_PORT}.`;
}

export function validateProjectForm({ name, repositoryUrl, port }: ProjectFormValues): FieldErrors {
  const errors: FieldErrors = {
    name: nameError(name),
    repository_url: repositoryUrlError(repositoryUrl.trim()),
    port: portError(port.trim()),
  };
  return Object.fromEntries(Object.entries(errors).filter(([, message]) => message));
}

export function toCreateInstanceRequest(values: ProjectFormValues): CreateInstanceRequest {
  const port = values.port.trim();
  return {
    name: values.name,
    repository_url: values.repositoryUrl.trim(),
    ...(port && { port: Number(port) }),
  };
}
