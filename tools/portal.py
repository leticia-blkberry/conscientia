#!/usr/bin/env python3
"""Build or recover the encrypted student portal.

The site is public (GitHub Pages), so the portal's content is never committed in
plain text. Its source lives in portal-content/ (ignored by git):

  portal-content/content.html   the portal sections (HTML, with data-i18n keys)
  portal-content/es.json        Spanish text for those keys
  portal-content/dieta/, portal-content/psilocibina/, portal-content/bano/
                                source text (ES + EN) of the protected reading pages; build-pages.py
                                makes portal-content/pages/<name>.html + <name>-es.json from it,
                                sealed here into assets/portal/<name>.json
  portal-content/files/         handouts; name them <key>-en.pdf and <key>-es.pdf,
                                matching data-file="<key>" on a download button

Commands (run from the repository root):

  python3 tools/portal.py build     encrypt portal-content/ into assets/portal/
  python3 tools/portal.py extract   decrypt assets/portal/ back into portal-content/
  python3 tools/portal.py build staff     the staff portal: portal-content/staff/ into assets/staff/ (STAFF_PASSWORD)
  python3 tools/portal.py extract staff   decrypt assets/staff/ back into portal-content/staff/

The password comes from the PORTAL_PASSWORD environment variable, or is asked for.
Changing the password: run `extract` with the old one, then `build` with the new one.

Encryption: PBKDF2-HMAC-SHA256 (600,000 rounds, random salt) derives a 256-bit key;
the content and every file are sealed with AES-256-GCM, each with its own random IV.
The browser does the same with the Web Crypto API in portal.html.
"""
import base64, getpass, json, os, secrets, shutil, sys
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

SRC = 'portal-content'
OUT = os.path.join('assets', 'portal')
if len(sys.argv) > 2 and sys.argv[2] == 'staff':
    SRC = os.path.join('portal-content', 'staff')
    OUT = os.path.join('assets', 'staff')
    ENV = 'STAFF_PASSWORD'
else:
    ENV = 'PORTAL_PASSWORD'
ITER = 600_000
NAMES = {  # download names for handouts; anything else keeps its own file name
    'agreements': {'en': 'Conscientia - Caring for ancestral knowledge.pdf', 'es': 'Conscientia - Cuidar el conocimiento ancestral.pdf'},
    'circle': {'en': 'Conscientia - Preparing for an online circle.pdf', 'es': 'Conscientia - Prepararte para un circulo en linea.pdf'},
    'perdon': {'en': 'Conscientia - La Dieta del Perdon.pdf', 'es': 'Conscientia - La Dieta del Perdon.pdf'},
    'plantilla': {'en': 'Conscientia - La Dieta del Perdon, plantilla para escribir.pdf', 'es': 'Conscientia - La Dieta del Perdon, plantilla para escribir.pdf'},
    'psilocibina': {'en': 'Conscientia - Preparacion fisica, mental y espiritual.pdf', 'es': 'Conscientia - Preparacion fisica, mental y espiritual.pdf'},
    'bano': {'en': 'Conscientia - Ancestral cleansing bath.pdf', 'es': 'Conscientia - Bano de limpieza ancestral.pdf'},
    'paso1': {'en': 'ASEDUPAZ - Paso 1 Pensar Ancestral, guia.pdf', 'es': 'ASEDUPAZ - Paso 1 Pensar Ancestral, guia.pdf'},
    'medicines': {'en': 'Conscientia - Ancestral medicines, questions to ask first.pdf', 'es': 'Conscientia - Medicinas ancestrales, preguntas antes de participar.pdf'},
}
b64 = lambda b: base64.b64encode(b).decode()
unb64 = base64.b64decode


def key_for(password, salt):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(password.encode('utf-8'))


def password(confirm):
    pw = os.environ.get(ENV) or getpass.getpass('Portal password: ')
    if confirm and ENV not in os.environ and getpass.getpass('Again: ') != pw:
        sys.exit('The passwords do not match.')
    if confirm and len(pw) < 12:
        sys.exit('Use at least 12 characters: anyone can download the encrypted file and try passwords offline.')
    return pw


def build():
    pw = password(confirm=True)
    salt = secrets.token_bytes(16)
    aes = AESGCM(key_for(pw, salt))
    seal = lambda data: (iv := secrets.token_bytes(12)) + aes.encrypt(iv, data, None)
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'f'))
    files = {}
    fdir = os.path.join(SRC, 'files')
    for name in sorted(os.listdir(fdir)) if os.path.isdir(fdir) else []:
        stem, ext = os.path.splitext(name)
        key, _, lang = stem.rpartition('-')
        if lang not in ('en', 'es'):
            key, lang = stem, 'en'
        fid = secrets.token_hex(12)  # random, so file names reveal nothing
        with open(os.path.join(fdir, name), 'rb') as fh:
            data = fh.read()
        with open(os.path.join(OUT, 'f', fid + '.txt'), 'w') as fh:  # base64 text: served everywhere
            fh.write(b64(seal(data)))
        files.setdefault(key, {})[lang] = {
            'id': fid, 'src': name, 'type': 'application/pdf' if ext.lower() == '.pdf' else 'application/octet-stream',
            'name': NAMES.get(key, {}).get(lang, name)}
    payload = {
        'html': open(os.path.join(SRC, 'content.html'), encoding='utf-8').read(),
        'es': json.load(open(os.path.join(SRC, 'es.json'), encoding='utf-8')),
        'files': files,
    }
    iv = secrets.token_bytes(12)
    ct = aes.encrypt(iv, json.dumps(payload, ensure_ascii=False).encode('utf-8'), None)
    json.dump({'v': 1, 'kdf': 'PBKDF2-SHA256', 'iter': ITER, 'salt': b64(salt), 'iv': b64(iv), 'ct': b64(ct)},
              open(os.path.join(OUT, 'content.json'), 'w'))
    pdir = os.path.join(SRC, 'pages')
    for pf in sorted(os.listdir(pdir)) if os.path.isdir(pdir) else []:
        if not pf.endswith('.html'):
            continue
        name = pf[:-5]
        sdir = os.path.join(SRC, 'psilocibina' if name == 'psilocibina' else name)
        src = {n: open(os.path.join(sdir, n), encoding='utf-8').read() for n in sorted(os.listdir(sdir))} if os.path.isdir(sdir) else {}
        body = {'html': open(os.path.join(pdir, pf), encoding='utf-8').read(), 'es': json.load(open(os.path.join(pdir, name + '-es.json'), encoding='utf-8')), 'src': src}
        iv2 = secrets.token_bytes(12)
        json.dump({'v': 1, 'kdf': 'PBKDF2-SHA256', 'iter': ITER, 'salt': b64(salt), 'iv': b64(iv2),
                   'ct': b64(aes.encrypt(iv2, json.dumps(body, ensure_ascii=False).encode('utf-8'), None))},
                  open(os.path.join(OUT, name + '.json'), 'w'))
        print('Encrypted page', name, 'into', os.path.join(OUT, name + '.json'))
    print(f'Encrypted the portal and {sum(len(v) for v in files.values())} files into {OUT}/')


def extract():
    pw = password(confirm=False)
    box = json.load(open(os.path.join(OUT, 'content.json')))
    aes = AESGCM(key_for(pw, unb64(box['salt'])))
    try:
        payload = json.loads(aes.decrypt(unb64(box['iv']), unb64(box['ct']), None))
    except Exception:
        sys.exit('Wrong password.')
    os.makedirs(os.path.join(SRC, 'files'), exist_ok=True)
    open(os.path.join(SRC, 'content.html'), 'w', encoding='utf-8').write(payload['html'])
    json.dump(payload['es'], open(os.path.join(SRC, 'es.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for key, langs in payload['files'].items():
        for lang, f in langs.items():
            blob = unb64(open(os.path.join(OUT, 'f', f['id'] + '.txt')).read())
            open(os.path.join(SRC, 'files', f['src']), 'wb').write(aes.decrypt(blob[:12], blob[12:], None))
    for pf in sorted(os.listdir(OUT)):
        if not pf.endswith('.json') or pf == 'content.json':
            continue
        name = pf[:-5]
        b = json.load(open(os.path.join(OUT, pf)))
        body = json.loads(aes.decrypt(unb64(b['iv']), unb64(b['ct']), None))
        os.makedirs(os.path.join(SRC, name), exist_ok=True)
        os.makedirs(os.path.join(SRC, 'pages'), exist_ok=True)
        for n, txt in body.get('src', {}).items():
            open(os.path.join(SRC, name, n), 'w', encoding='utf-8').write(txt)
        open(os.path.join(SRC, 'pages', name + '.html'), 'w', encoding='utf-8').write(body['html'])
        json.dump(body['es'], open(os.path.join(SRC, 'pages', name + '-es.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'Recovered the portal source into {SRC}/')


if __name__ == '__main__':
    {'build': build, 'extract': extract}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: sys.exit(__doc__))()
