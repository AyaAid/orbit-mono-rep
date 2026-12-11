import { defineConfig } from 'vitepress';

export default defineConfig({
  lang: 'fr-FR',
  title: 'Orbit',
  description: 'Documentation du projet Orbit',
  markdown: { breaks: true },
  themeConfig: {
    nav: [
      { text: 'Accueil', link: '/' },
      { text: 'Démarrage', link: '/getting-started' },
      { text: 'Contrat', link: '/contract/' },
      { text: 'Conventions', link: '/conventions/git' },
      { text: 'Frontend', link: '/frontend/' },
      { text: 'Backend', link: '/backend/' },
    ],
    sidebar: [
      {
        text: 'Guide',
        items: [{ text: 'Démarrage', link: '/getting-started' }],
      },
      {
        text: 'Contrat API',
        items: [
          { text: 'Présentation', link: '/contract/' },
          { text: 'CONTRACT.md', link: '/contract/CONTRACT' },
        ],
      },
      {
        text: 'Conventions',
        items: [{ text: 'Git : branches, commits, PR', link: '/conventions/git' }],
      },
      {
        text: 'Frontend',
        items: [
          { text: 'Vue d\'ensemble', link: '/frontend/' },
          { text: 'Démarrage', link: '/frontend/getting-started' },
          { text: 'Accueil et navigation', link: '/frontend/features/home' },
          { text: 'Création de projet', link: '/frontend/features/project-creation' },
          { text: 'Page d\'un projet', link: '/frontend/features/project-detail' },
          { text: 'Composants', link: '/frontend/features/components' },
          { text: 'Client API', link: '/frontend/features/api-client' },
        ],
      },
      {
        text: 'Backend',
        items: [{ text: 'Vue d\'ensemble', link: '/backend/' }],
      },
    ],
  },
});
