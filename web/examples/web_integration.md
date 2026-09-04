# Web Integration (localhost & websites)

## localhost (`localhost.html`)
- RAFF API at `http://localhost:8000`, page at `http://localhost:3000` or `file://`.
- `CORS_ORIGINS=*` in `.env` for dev.
- Spec 4 used directly in browser: `name`, `ownerid`, `secret`, `version` + `fetch` with `X-App-Secret`/`X-Owner-Id`.

## websites (internet) — recommended proxy
Host RAFF at `https://api.yourdomain.com` (`CORS_ORIGINS=https://yourdomain.com`).
Browser never sees `secret`/`ownerid`; your backend proxies:

```
browser --(key)--> your-backend (/auth/license) --(name/ownerid/secret/version + key/hwid)--> RAFF API
```

See `website_proxy.js` (Express). For PHP:

```php
$payload=json_encode(["key"=>$key,"hwid"=>$_SERVER['REMOTE_ADDR'],"version"=>"1.0"]);
$ch=curl_init("https://api.yourdomain.com/api/v1/MyApp/license");
curl_setopt($ch,CURLOPT_POSTFIELDS,$payload);
curl_setopt($ch,CURLOPT_HTTPHEADER,["Content-Type: application/json","X-App-Secret: $secret","X-Owner-Id: $ownerid"]);
curl_setopt($ch,CURLOPT_RETURNTRANSFER,true);
echo curl_exec($ch);
```
