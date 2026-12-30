{
  const $ = id => document.getElementById(id);
  const BASE = $('portal').dataset.base || 'assets/portal/';
  const KEY = $('portal').dataset.key || 'cs-portal';
  const BOX = $('portal').dataset.box || 'content.json';
  const enc = new TextEncoder, dec = new TextDecoder;
  const unb64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const b64 = buf => btoa(String.fromCharCode(...new Uint8Array(buf)));
  const t = (en, es) => window.csI18n && csI18n.lang() === 'es' ? es : en;
  let box = null, key = null, files = {};
  const load = async () => {
    if (!box) {
      const r = await fetch(BASE + BOX, {
        cache: 'no-store'
      });
      if (!r.ok) throw new Error('missing');
      box = await r.json();
    }
    return box;
  };
  const derive = async (pw, b) => {
    const base = await crypto.subtle.importKey('raw', enc.encode(pw), 'PBKDF2', false, [ 'deriveKey' ]);
    return crypto.subtle.deriveKey({
      name: 'PBKDF2',
      hash: 'SHA-256',
      salt: unb64(b.salt),
      iterations: b.iter
    }, base, {
      name: 'AES-GCM',
      length: 256
    }, true, [ 'decrypt' ]);
  };
  const open = async (k, b) => {
    const plain = await crypto.subtle.decrypt({
      name: 'AES-GCM',
      iv: unb64(b.iv)
    }, k, unb64(b.ct));
    return JSON.parse(dec.decode(plain));
  };
  const show = payload => {
    files = payload.files || {};
    $('portalBody').innerHTML = payload.html;
    if (window.csI18n) csI18n.extend(payload.es);
    $('lock').hidden = true;
    $('portal').hidden = false;
    document.dispatchEvent(new CustomEvent('cs:unlocked'));
  };
  const remember = async (k, keep) => {
    const raw = b64(await crypto.subtle.exportKey('raw', k));
    const val = JSON.stringify({
      salt: box.salt,
      k: raw
    });
    try {
      (keep ? localStorage : sessionStorage).setItem(KEY, val);
    } catch (e) {}
  };
  const forget = () => {
    try {
      localStorage.removeItem(KEY);
      sessionStorage.removeItem(KEY);
    } catch (e) {}
  };
  const say = (msg, isError) => {
    const s = $('lockMsg');
    s.textContent = msg;
    s.classList.toggle('err', !!isError);
  };
  $('lockForm').addEventListener('submit', async e => {
    e.preventDefault();
    const pw = $('pw').value;
    if (!pw) {
      say(t('Enter the password.', 'Escribe la contraseña.'), true);
      $('pw').focus();
      return;
    }
    const btn = $('pwBtn');
    btn.disabled = true;
    $('lockForm').setAttribute('aria-busy', 'true');
    say(t('Checking…', 'Comprobando…'));
    try {
      const b = await load();
      const k = await derive(pw, b);
      let payload;
      try {
        payload = await open(k, b);
      } catch (err) {
        say(t('That password is not right. Check it and try again.', 'La contraseña no es correcta. Revísala e inténtalo de nuevo.'), true);
        $('pw').setAttribute('aria-invalid', 'true');
        $('pw').select();
        return;
      }
      key = k;
      await remember(k, $('keep').checked);
      $('pw').value = '';
      $('pw').removeAttribute('aria-invalid');
      say('');
      show(payload);
      $('portalTitle').focus();
    } catch (err) {
      say(t('This space could not be loaded. Check your connection and try again.', 'No se pudo cargar este espacio. Revisa tu conexión e inténtalo de nuevo.'), true);
    } finally {
      btn.disabled = false;
      $('lockForm').removeAttribute('aria-busy');
    }
  });
  $('showPw').addEventListener('change', e => {
    $('pw').type = e.target.checked ? 'text' : 'password';
  });
  $('signOut').addEventListener('click', () => {
    forget();
    key = null;
    files = {};
    $('portalBody').innerHTML = '';
    $('portal').hidden = true;
    $('lock').hidden = false;
    say(t('You have signed out.', 'Cerraste la sesión.'));
    $('pw').focus();
  });
  document.addEventListener('click', async e => {
    const btn = e.target.closest('button.dl');
    if (!btn || !key) return;
    const set = files[btn.dataset.file] || {};
    const f = set[csI18n && csI18n.lang() === 'es' ? 'es' : 'en'] || set.en || set.es;
    if (!f) return;
    btn.disabled = true;
    btn.setAttribute('aria-busy', 'true');
    try {
      const blob = unb64((await (await fetch(BASE + 'f/' + f.id + '.txt')).text()).trim());
      const data = await crypto.subtle.decrypt({
        name: 'AES-GCM',
        iv: blob.slice(0, 12)
      }, key, blob.slice(12));
      const url = URL.createObjectURL(new Blob([ data ], {
        type: f.type
      }));
      const a = Object.assign(document.createElement('a'), {
        href: url,
        download: f.name
      });
      document.body.append(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 3e4);
    } catch (err) {
      alert(t('The file could not be downloaded. Try again.', 'No se pudo descargar el archivo. Inténtalo de nuevo.'));
    } finally {
      btn.disabled = false;
      btn.removeAttribute('aria-busy');
    }
  });
  (async () => {
    let saved = null;
    try {
      saved = JSON.parse(sessionStorage.getItem(KEY) || localStorage.getItem(KEY) || 'null');
    } catch (e) {}
    if (!saved) return;
    try {
      const b = await load();
      if (saved.salt !== b.salt) {
        forget();
        return;
      }
      const k = await crypto.subtle.importKey('raw', unb64(saved.k), 'AES-GCM', true, [ 'decrypt' ]);
      const payload = await open(k, b);
      key = k;
      show(payload);
    } catch (e) {
      forget();
    }
  })();
  if (!window.crypto || !crypto.subtle) {
    say(t('This browser cannot open this space. Please use an up-to-date browser.', 'Este navegador no puede abrir este espacio. Usa un navegador actualizado.'), true);
    $('pwBtn').disabled = true;
  }
}