import { useState, type ChangeEvent, type FormEvent } from 'react';
import Button from '../components/ui/Button';
import Callout from '../components/ui/Callout';
import Card from '../components/ui/Card';
import TextField from '../components/ui/TextField';
import type { InstanceField } from '../types/instance';
import { useCreateProject } from './useCreateProject';
import type { ProjectFormValues } from './validation';
import styles from './ProjectForm.module.css';

const INITIAL_VALUES: ProjectFormValues = { name: '', repositoryUrl: '', port: '8000' };

export default function ProjectForm() {
  const [values, setValues] = useState(INITIAL_VALUES);
  const { fieldErrors, formError, isSubmitting, submit, clearFieldError } = useCreateProject();

  function handleChange(key: keyof ProjectFormValues, field: InstanceField) {
    return (event: ChangeEvent<HTMLInputElement>) => {
      setValues((current) => ({ ...current, [key]: event.target.value }));
      clearFieldError(field);
    };
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void submit(values);
  }

  return (
    <Card as="form" className={styles.form} onSubmit={handleSubmit} noValidate>
      <h2>Informations du projet</h2>
      {formError && (
        <p className={styles.error} role="alert">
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
      <Callout>
        Le dépôt doit contenir un Dockerfile à la racine. Sans lui, le projet passera en FAILED dès
        l'étape de build.
      </Callout>
      <div className={styles.divider} />
      <div className={styles.actions}>
        <Button variant="secondary" to="/">
          Annuler
        </Button>
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? 'Création…' : 'Créer le projet'}
        </Button>
      </div>
    </Card>
  );
}
