const express = require('express');
const app = express();
const port = process.env.PORT || 3000;

app.get('/', (_, res) => {
  res.send(`
    <h1>Kolb-FCR Mediator Dashboard (Placeholder)</h1>
    <p>API tersedia di <a href="http://localhost:8000/docs">http://localhost:8000/docs</a></p>
    <ul>
      <li>Cohort Overview (coming soon)</li>
      <li>Profil Individu (coming soon)</li>
      <li>Rekomendasi Axis→Quadrant (coming soon)</li>
      <li>Audit & OPE (coming soon)</li>
    </ul>
  `);
});

app.listen(port, () => {
  console.log(`Web placeholder running on http://localhost:${port}`);
});
