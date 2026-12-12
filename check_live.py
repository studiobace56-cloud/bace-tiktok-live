"""TikTok LIVE status: best-effort, errors = unknown; no invented viewer counts."""
import asyncio, json, datetime
from pathlib import Path
from TikTokLive import TikTokLiveClient

HANDLES = json.loads(Path(__file__).with_name('hosts.json').read_text(encoding='utf-8'))
LIMIT = asyncio.Semaphore(3)

async def check_one(handle):
    client = None
    try:
        client = TikTokLiveClient(unique_id='@'+handle)
        is_live = await asyncio.wait_for(client.is_live(), timeout=22)
        if type(is_live) is not bool:
            return {'handle':handle, 'status':'unknown','viewers':None}
        return {'handle':handle,'status':'live' if is_live else 'offline','viewers':None}
    except Exception as exc:
        print('Check failed:',handle,type(exc).__name__)
        return {'handle':handle,'status':'unknown','viewers':None}
    finally:
        try:
            if client: await asyncio.wait_for(client.disconnect(), timeout=3)
        except Exception: pass

async def check(handle):
    async with LIMIT:
        return await check_one(handle)

async def main():
    profiles = await asyncio.gather(*(check(handle) for handle in HANDLES))
    data = {'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profiles':profiles}
    Path('live-status.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
    print(data)

if __name__ == '__main__':
    asyncio.run(main())

