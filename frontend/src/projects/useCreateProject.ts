import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router';
import { api, ApiError } from '../api/client';
import type { FieldErrors, InstanceField } from '../types/instance';
import { rememberProject } from './knownProjects';
import { toCreateInstanceRequest, validateProjectForm, type ProjectFormValues } from './validation';

function toFormError(error: unknown): string {
  if (!(error instanceof ApiError)) {
    return 'Impossible de joindre l’API Orbit. Vérifie qu’elle est démarrée, puis réessaie.';
  }
  if (error.status === 400 || error.status === 422) return error.message;
  return `La création a échoué (erreur ${error.status}). Réessaie dans un instant.`;
}

export function useCreateProject() {
  const navigate = useNavigate();
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const isMounted = useRef(true);

  /** Tracks whether the form is still shown, so a late response does not redirect. */
  useEffect(() => {
    isMounted.current = true;
    return () => {
      isMounted.current = false;
    };
  }, []);

  async function submit(values: ProjectFormValues): Promise<void> {
    const errors = validateProjectForm(values);
    setFieldErrors(errors);
    setFormError(null);
    if (Object.keys(errors).length > 0) return;

    setIsSubmitting(true);
    try {
      const project = await api.createInstance(toCreateInstanceRequest(values));
      rememberProject(project);
      if (isMounted.current) navigate(`/projects/${encodeURIComponent(project.id)}`);
    } catch (error) {
      const apiFieldErrors = error instanceof ApiError ? error.fieldErrors : {};
      setFieldErrors(apiFieldErrors);
      if (Object.keys(apiFieldErrors).length === 0) setFormError(toFormError(error));
      setIsSubmitting(false);
    }
  }

  function clearFieldError(field: InstanceField): void {
    setFormError(null);
    setFieldErrors((errors) => ({ ...errors, [field]: undefined }));
  }

  return { fieldErrors, formError, isSubmitting, submit, clearFieldError };
}
