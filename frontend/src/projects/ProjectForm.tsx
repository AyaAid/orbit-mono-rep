import { useState, type ChangeEvent, type FormEvent } from 'react';
import { Link } from 'react-router';
import iconInfo from '../assets/icon-info.svg';
import TextField from '../components/TextField';
import type { ProjectField } from '../types/project';
import { useCreateProject } from './useCreateProject';
import type { ProjectFormValues } from './validation';

const INITIAL_VALUES: ProjectFormValues = { name: '', repositoryUrl: '', port: '8000' };

/** Renders the project creation form with its validation and API errors. */
export default function ProjectForm() {
  const [values, setValues] = useState(INITIAL_VALUES);
  const { fieldErrors, formError, isSubmitting, submit, clearFieldError } = useCreateProject();

  /** Returns the change handler that updates one value and clears its error. */
  function handleChange(key: keyof ProjectFormValues, field: ProjectField) {
    /** Stores the typed value. */
    return (event: ChangeEvent<HTMLInputElement>) => {
      setValues((current) => ({ ...current, [key]: event.target.value }));
      clearFieldError(field);
    };
  }

  /** Submits the form without reloading the page. */
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void submit(values);
  }

  return (
    <form className="card form" onSubmit={handleSubmit} noValidate>
      <h2>Informations du projet</h2>
      {formError && (
        <p className="form-error" role="alert">
          {formError}
        </p>
      )}
      <TextField
        id="name"
        label="Nom du projet"
        helper="Minuscules, chiffres et tirets. Utilisé dans le nom de l'image et l'URL."
        placeholder="boutique-api"
        autoComplete="off"
        value={values.name}
        error={fieldErrors.name}
        readOnly={isSubmitting}
        onChange={handleChange('name', 'name')}
      />
      <TextField
        id="repository-url"
        type="url"
        label="URL du dépôt Git"
        helper="URL http(s) d'un dépôt accessible par la plateforme."
        placeholder="https://github.com/orbit-demo/boutique-api.git"
        value={values.repositoryUrl}
        error={fieldErrors.repository_url}
        readOnly={isSubmitting}
        onChange={handleChange('repositoryUrl', 'repository_url')}
      />
      <TextField
        id="port"
        inputMode="numeric"
        label="Port de l'application (optionnel)"
        helper="Port écouté par le conteneur. 8000 par défaut."
        value={values.port}
        error={fieldErrors.port}
        readOnly={isSubmitting}
        onChange={handleChange('port', 'port')}
      />
      <div className="callout">
        <img src={iconInfo} alt="" />
        <p>
          Le dépôt doit contenir un Dockerfile à la racine. Sans lui, le projet passera en FAILED
          dès l'étape de build.
        </p>
      </div>
      <div className="divider" />
      <div className="form-actions">
        <Link className="button button-secondary" to="/">
          Annuler
        </Link>
        <button className="button button-primary" type="submit" disabled={isSubmitting}>
          {isSubmitting ? 'Création…' : 'Créer le projet'}
        </button>
      </div>
    </form>
  );
}
