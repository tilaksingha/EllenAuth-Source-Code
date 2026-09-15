import asyncio
from api.mongo import init_mongo, get_mongo
from datetime import datetime, timezone, timedelta
import secrets

async def setup():
    await init_mongo()
    m = get_mongo()
    email = 'test-http@example.com'
    client = await m.clients.find_one({'email': email})
    if not client:
        from api.helpers import generate_ownerid, generate_secret
        from common.crypto import hash_password
        ownerid = generate_ownerid()
        secret = generate_secret(64)
        web_token = secrets.token_urlsafe(32)
        doc = {
            'email': email,
            'ownerid': ownerid,
            'secret': secret,
            'version': '1.0',
            'premium': False,
            'limits': {'max_apps': 1, 'max_keys_per_app': 50},
            'password_hash': hash_password('testpass123'),
            'security_questions': [],
            'security_code_hash': hash_password('testcode'),
            'created_at': datetime.now(timezone.utc),
            'web_token': web_token,
            'web_token_exp': datetime.now(timezone.utc) + timedelta(days=7),
            'via': 'test',
        }
        await m.clients.insert_one(doc)
        client = await m.clients.find_one({'email': email})
    else:
        if not client.get('web_token'):
            web_token = secrets.token_urlsafe(32)
            await m.clients.update_one({'_id': client['_id']}, {'$set': {'web_token': web_token, 'web_token_exp': datetime.now(timezone.utc) + timedelta(days=7)}})
            client['web_token'] = web_token
        # refresh expiry if needed
        exp = client.get('web_token_exp')
        if exp and exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        if not exp or exp < datetime.now(timezone.utc):
            web_token = secrets.token_urlsafe(32)
            await m.clients.update_one({'_id': client['_id']}, {'$set': {'web_token': web_token, 'web_token_exp': datetime.now(timezone.utc) + timedelta(days=7)}})
            client = await m.clients.find_one({'_id': client['_id']})
    return client

async def test_http():
    client = await setup()
    token = client['web_token']
    print('token', token[:10]+'...')
    # Use TestClient
    from fastapi.testclient import TestClient
    from api.main import app
    tc = TestClient(app)
    # Test POST /api/discord/link-code
    resp = tc.post('/api/discord/link-code', headers={'Authorization': f'Bearer {token}'})
    print('status', resp.status_code)
    print('json', resp.json())
    assert resp.status_code == 200
    j = resp.json()
    assert 'code' in j
    assert 'expires_at' in j
    print('POST /api/discord/link-code works via TestClient')
    # Test duplicate endpoint should 404 (since removed)
    resp2 = tc.post('/api/web/link-code/generate', headers={'Authorization': f'Bearer {token}'})
    print('old endpoint status (should be 404)', resp2.status_code)
    # Should be 404 because route removed
    # Cleanup
    from api.mongo import get_mongo
    m = get_mongo()
    await m.link_codes.delete_many({'ownerid': client['ownerid']})
    await m.clients.delete_many({'email': 'test-http@example.com'})
    print('cleanup done')

asyncio.run(test_http())
