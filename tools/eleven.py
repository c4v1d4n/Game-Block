# ElevenLabs ilə Şahmat Akademiyası səsləri: bayquş müəllim səsi + effektlər.
# İstifadə: python tools/eleven.py design   → 3 bayquş səsi nümunəsi (docs/sounds/previews)
#           python tools/eleven.py build N  → N-ci nümunədən səs yaradır, bütün cümlələri və effektləri hazırlayır
import base64, json, os, re, sys, time, urllib.request, urllib.error
KEY = os.environ.get('ELEVENLABS_API_KEY', '').strip()
if not KEY: sys.exit('ELEVENLABS_API_KEY secret təyin olunmayıb')
API = 'https://api.elevenlabs.io'
OUT = 'sahmat/src/main/assets/sounds'
PREV = 'docs/sounds/previews'
VOICE_DESC = ("A warm, wise and playful cartoon owl teacher for children. Kind middle-aged male voice, soft and slightly "
              "raspy, gentle round hooting quality, expressive storyteller, cheerful and encouraging, speaks clearly at a calm pace.")
SAMPLE = ("Salam, şahmatçı! Mən Bayquş müəlliməm. Bu gün səninlə şahmat dünyasına səyahət edəcəyik. "
          "Fiqurlarla tanış olacağıq, maraqlı tapmacalar həll edəcəyik. Hazırsan? Onda başlayaq!")

def req(path, body=None, binary=False, method='POST'):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(API + path, data=data, method=method, headers={'xi-api-key': KEY, 'Content-Type': 'application/json'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(r, timeout=180) as resp:
                raw = resp.read()
                return raw if binary else json.loads(raw)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors='ignore')[:300]
            if e.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(5 * (attempt + 1)); continue
            sys.exit(f'HTTP {e.code} {path}: {msg}')

def design():
    os.makedirs(PREV, exist_ok=True)
    res = req('/v1/text-to-voice/design', {'voice_description': VOICE_DESC, 'text': SAMPLE})
    ids = []
    for i, p in enumerate(res.get('previews', [])[:3], 1):
        open(f'{PREV}/owl_{i}.mp3', 'wb').write(base64.b64decode(p['audio_base_64']))
        ids.append(p['generated_voice_id'])
    json.dump({'ids': ids, 'description': VOICE_DESC}, open(f'{PREV}/previews.json', 'w'), indent=1)
    print('nümunələr:', len(ids))

def tts_text(x):
    t = re.sub(r'\s+([.,!?])', r'\1', x['text'])
    return (x.get('tag', '') + ' ' + t).strip()

def build(pick):
    os.makedirs(OUT + '/voice', exist_ok=True)
    vf = 'docs/sounds/voice.json'
    if os.path.exists(vf) and json.load(open(vf)).get('pick') == pick:
        voice_id = json.load(open(vf))['voice_id']
    else:
        ids = json.load(open(f'{PREV}/previews.json'))['ids']
        v = req('/v1/text-to-voice', {'voice_name': 'Bayquş müəllim', 'voice_description': VOICE_DESC, 'generated_voice_id': ids[pick - 1]})
        voice_id = v['voice_id']
        json.dump({'voice_id': voice_id, 'pick': pick}, open(vf, 'w'))
        for f in os.listdir(OUT + '/voice'): os.remove(f'{OUT}/voice/{f}')   # yeni səs — köhnə faylları sil
    man = {'sfx': {}, 'voice': {}}
    lines = json.load(open('tools/voice_lines.json'))
    for x in lines:
        path = f"{OUT}/voice/{x['key']}.mp3"
        if not os.path.exists(path):
            audio = req(f'/v1/text-to-speech/{voice_id}?output_format=mp3_44100_64',
                        {'text': tts_text(x), 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8}}, binary=True)
            open(path, 'wb').write(audio); print('səs:', x['key'], x['text'][:40])
        man['voice'][x['key']] = f"sounds/voice/{x['key']}.mp3"
    for k, p in json.load(open('tools/sfx_prompts.json')).items():
        path = f'{OUT}/{k}.mp3'
        if not os.path.exists(path):
            audio = req('/v1/sound-generation?output_format=mp3_44100_64', {'text': p['text'], 'duration_seconds': p['dur'], 'prompt_influence': 0.6}, binary=True)
            open(path, 'wb').write(audio); print('effekt:', k)
        man['sfx'][k] = f'sounds/{k}.mp3'
    json.dump(man, open(f'{OUT}/manifest.json', 'w'), indent=1)
    print('hazır:', len(man['voice']), 'cümlə,', len(man['sfx']), 'effekt')

def inject():
    # Faylların siyahısını tətbiqə yaz (APK və GitHub Pages versiyası)
    man = json.load(open(f'{OUT}/manifest.json'))
    for f in ('sahmat/src/main/assets/index.html', 'docs/sahmat/index.html'):
        if not os.path.exists(f): continue
        h = open(f, encoding='utf-8').read()
        h = re.sub(r'const SOUND_FILES=/\*SFXMAN\*/\{[^;]*?\};', 'const SOUND_FILES=/*SFXMAN*/' + json.dumps(man['sfx']) + ';', h)
        h = re.sub(r'const VOICE_FILES=/\*VOXMAN\*/\{[^;]*?\};', 'const VOICE_FILES=/*VOXMAN*/' + json.dumps(man['voice']) + ';', h)
        open(f, 'w', encoding='utf-8').write(h)
    import shutil
    if os.path.exists('docs/sahmat'):
        shutil.rmtree('docs/sahmat/sounds', ignore_errors=True); shutil.copytree(OUT, 'docs/sahmat/sounds')
    print('siyahı tətbiqə yazıldı')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    pick = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    if mode == 'design': design()
    elif mode == 'build': build(pick); inject()
    else:
        if not os.path.exists(f'{PREV}/previews.json'): design()
        build(pick); inject()
