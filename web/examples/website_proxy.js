// RAFF AUTH — Website (internet) Example — SERVER PROXY (recommended)
// Don't expose secret/ownerid in browser JS; proxy via your backend.
// Client (browser) -> Your backend (/auth/license) -> RAFF API (api.yourdomain.com)

// Node/Express backend (api.yourdomain.com hosted RAFF AUTH)
import express from 'express';
import fetch from 'node-fetch';
const app = express();
app.use(express.json());
const RAFF_API = process.env.RAFF_API || "https://api.yourdomain.com";
const NAME = process.env.RAFF_NAME;        // app name
const OWNERID = process.env.RAFF_OWNERID;  // ownerid
const SECRET = process.env.RAFF_SECRET;    // secret
const VERSION = process.env.RAFF_VERSION || "1.0";

app.post('/auth/init', async (req, res) => {
  const r = await fetch(`${RAFF_API}/api/v1/${NAME}/init`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-App-Secret': SECRET, 'X-Owner-Id': OWNERID },
    body: JSON.stringify({ version: VERSION, secret: SECRET })
  });
  res.json(await r.json());
});

app.post('/auth/license', async (req, res) => {
  // req.body = { key, hwid? } ; hwid can be req.ip or fingerprint from client
  const { key, hwid } = req.body;
  const r = await fetch(`${RAFF_API}/api/v1/${NAME}/license`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-App-Secret': SECRET, 'X-Owner-Id': OWNERID },
    body: JSON.stringify({ key, hwid: hwid || req.ip, version: VERSION })
  });
  const data = await r.json();
  // Set session cookie instead of returning token to browser if you prefer
  res.json(data);
});

// Browser then calls your backend, not RAFF directly:
// await fetch('/auth/license', {method:'POST', body:JSON.stringify({key: 'RAFF-XXXX'})})
app.listen(3000, () => console.log('proxy on :3000'));
