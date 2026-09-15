import asyncio
from api.mongo import init_mongo, get_mongo
from datetime import datetime, timezone, timedelta
import secrets

async def test():
    await init_mongo()
    m = get_mongo()
    # Create legacy test user
    email = 'test-legacy@example.com'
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
            'password_hash': hash_password('legacypass'),
            'security_questions': [],
            'security_code_hash': hash_password('legacycod3'),
            'created_at': datetime.now(timezone.utc),
            'web_token': web_token,
            'web_token_exp': datetime.now(timezone.utc) + timedelta(days=7),
            'via': 'test',
        }
        await m.clients.insert_one(doc)
        client = await m.clients.find_one({'email': email})
        print('created legacy client', client['ownerid'])
    else:
        print('found legacy', client['ownerid'])
        if client.get('discord_id'):
            await m.clients.update_one({'_id': client['_id']}, {'$unset': {'discord_id': '', 'linked_at': ''}})
            client = await m.clients.find_one({'_id': client['_id']})

    # Simulate bot legacy connect logic
    from common.crypto import verify_password
    discord_id = '888888888888888888'
    # Ensure discord not linked elsewhere
    await m.clients.delete_many({'discord_id': discord_id})
    # The bot's legacy logic would query by email
    import re
    query = {"email": email.lower()}
    c = await m.clients.find_one(query)
    print('found by email', c['email'])
    pw_ok = verify_password('legacypass', c.get('password_hash',''))
    sec_ok = verify_password('legacycod3', c.get('security_code_hash',''))
    print('pw_ok', pw_ok, 'sec_ok', sec_ok)
    if pw_ok and sec_ok:
        await m.clients.update_one({'_id': c['_id']}, {'$set': {'discord_id': discord_id, 'linked_at': datetime.now(timezone.utc)}})
        print('legacy linked success')
        updated = await m.clients.find_one({'_id': c['_id']})
        print('discord_id now', updated.get('discord_id'))
        # Now test unlink via shared
        from api.helpers import unlink_discord_account
        ok, msg = await unlink_discord_account(discord_id, initiated_by="discord")
        print('unlink legacy', ok, msg)
        assert ok
        # Clean
        await m.clients.delete_many({'email': email})
        await m.clients.delete_many({'discord_id': discord_id})
        print('legacy test passed')
    else:
        print('fail')

asyncio.run(test())
