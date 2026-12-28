# credly-readme-github

Muestra tus insignias de Credly en tu README de GitHub, cada una con su nombre, emisor y enlace de verificación. Se actualiza solo cada lunes.

## Uso

1. En el README de tu perfil, agrega:

   ```html
   <!-- CREDLY:START -->
<p align="center">
  <a href="https://www.credly.com/badges/2de933f8-a93c-4770-82f1-29ca8aba97ca"><img src="./credly/2de933f8-a93c-4770-82f1-29ca8aba97ca.svg" width="190" alt="Introduction to Cybersecurity" title="Introduction to Cybersecurity"></a>
  <a href="https://www.credly.com/badges/e17e4422-65f9-4bf7-b816-f8651e2ed968"><img src="./credly/e17e4422-65f9-4bf7-b816-f8651e2ed968.svg" width="190" alt="Linux Unhatched" title="Linux Unhatched"></a>
  <a href="https://www.credly.com/badges/26271b2a-1827-4ea9-834f-0da3513f2496"><img src="./credly/26271b2a-1827-4ea9-834f-0da3513f2496.svg" width="190" alt="CCNA: Introduction to Networks" title="CCNA: Introduction to Networks"></a>
</p>
<!-- CREDLY:END -->
   ```

2. En tu repo de perfil, crea `.github/workflows/credly.yml` con este contenido:

   ```yaml
   name: Actualizar insignias de Credly

   on:
     schedule:
       - cron: "0 12 * * 1"
     workflow_dispatch:

   permissions:
     contents: write

   jobs:
     badges:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: actions/checkout@v4
           with:
             repository: ma472168/credly-readme-github
             path: tool
         - run: python3 tool/generate.py
           env:
             CREDLY_USER: tu-usuario-de-credly
         - run: |
             git add README.md credly
             git diff --cached --quiet && exit 0
             git config user.name "github-actions[bot]"
             git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
             git commit -m "Actualiza insignias de Credly"
             git pull --rebase --autostash
             git push
   ```

3. Cambia `tu-usuario-de-credly` y ejecuta el workflow desde **Actions**.

Solo aparecen las insignias públicas y aceptadas.