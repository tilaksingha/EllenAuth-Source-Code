# Web Integration (Internet & Localhost)

## Localhost (development)
- API runs at `http://localhost:8000`
- Page at `http://localhost:3000` or file://
- Set `CORS_ORIGINS=*` in `.env` for dev

## Internet (production)
- Host API at `https://api.yourdomain.com`
- In `.env`: `CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com`
- Use HTTPS for all SDK calls
- Secret is visible in browser JS! For web, consider:
  - Option A: Public `app_name` + `version` only, validate license server-side in your backend, not directly from browser (recommended)
  - Option B: Keep `secret` in backend proxy, browser calls your backend which calls RAFF API

### Server-side proxy example (Node/Express)
```js
// server.js - never expose secret to client
app.post('/auth/license', async (req, res) => {
  const r = await fetch(`${RAFF_API}/api/v1/${APP_NAME}/license`, {
    method: 'POST',
    headers: { 'X-App-Secret': SECRET, 'Content-Type': 'application/json' },
    body: JSON.stringify({ key: req.body.key, hwid: req.ip, version: VERSION })
  });
  const data = await r.json();
  res.json(data);
});
```

### PHP localhost example
```php
$payload = json_encode(["key"=>$key,"hwid"=>$_SERVER['REMOTE_ADDR'],"version"=>"1.0"]);
$ch = curl_init("http://localhost:8000/api/v1/MyApp/license");
curl_setopt($ch, CURLOPT_POSTFIELDS, $payload);
curl_setopt($ch, CURLOPT_HTTPHEADER, ["Content-Type: application/json","X-App-Secret: $secret"]);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
$response = curl_exec($ch);
```
