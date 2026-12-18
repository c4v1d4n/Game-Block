# "Qısqanc at" cizgi filmi üçün ElevenLabs səs effektləri.
# İstifadə: python tools/cartoon_sfx.py            → yalnız olmayan faylları yaradır
#           python tools/cartoon_sfx.py 03_screech  → göstərilən açarları yenidən yaradır (vergüllə)
import json, os, sys, time, urllib.request, urllib.error
KEY = os.environ.get('ELEVENLABS_API_KEY', '').strip()
if not KEY: sys.exit('ELEVENLABS_API_KEY secret təyin olunmayıb')
API = 'https://api.elevenlabs.io'
OUT = 'cartoon/sfx'

def sfx(text, dur):
    body = json.dumps({'text': text, 'duration_seconds': dur, 'prompt_influence': 0.6}).encode()
    r = urllib.request.Request(API + '/v1/sound-generation?output_format=mp3_44100_128', data=body, method='POST',
                               headers={'xi-api-key': KEY, 'Content-Type': 'application/json'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(r, timeout=180) as resp: return resp.read()
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors='ignore')[:300]
            if e.code in (429, 500, 502, 503) and attempt < 3: time.sleep(5 * (attempt + 1)); continue
            sys.exit(f'HTTP {e.code}: {msg}')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    redo = set(sys.argv[1].split(',')) if len(sys.argv) > 1 and sys.argv[1].strip() else set()
    prompts = json.load(open('tools/cartoon_sfx.json'))
    used = 0
    for k, p in prompts.items():
        path = f'{OUT}/{k}.mp3'
        if os.path.exists(path) and k not in redo: continue
        open(path, 'wb').write(sfx(p['text'], p['dur'])); used += len(p['text']); print('effekt:', k)
    json.dump({k: f'{k}.mp3' for k in prompts}, open(f'{OUT}/manifest.json', 'w'), indent=1)
    print('hazır, bu dəfə istifadə olunan mətn:', used, 'simvol')
