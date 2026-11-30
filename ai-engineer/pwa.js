(() => {
  'use strict';
  const isIOS = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const standalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
  const hint = document.getElementById('pwa-install-hint');
  const text = hint?.querySelector('.pwa-hint-text');
  const button = hint?.querySelector('.pwa-install-button');
  const dismiss = hint?.querySelector('.pwa-dismiss');
  const dismissed = key => { try { return localStorage.getItem(key) === '1'; } catch (_) { return false; } };
  const hide = () => { if (hint) hint.hidden = true; };
  dismiss?.addEventListener('click', () => {
    try { localStorage.setItem(isIOS ? 'pwa-ios-hint-dismissed' : 'pwa-android-install-dismissed', '1'); } catch (_) {}
    hide();
  });
  if (isIOS && !standalone && hint && text && !dismissed('pwa-ios-hint-dismissed')) {
    text.textContent = 'Pour installer : touche Partager puis Sur l’écran d’accueil';
    hint.hidden = false;
  }
  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {
    window.addEventListener('load', () => navigator.serviceWorker.register('./sw.js', { scope: './' }).catch(err => console.warn('Service worker non enregistré :', err)));
  }
  let installPrompt = null;
  window.addEventListener('beforeinstallprompt', event => {
    event.preventDefault(); installPrompt = event;
    if (!standalone && hint && text && button && !dismissed('pwa-android-install-dismissed')) {
      text.textContent = 'Installer cette application sur votre appareil ?';
      button.hidden = false; hint.hidden = false;
    }
  });
  button?.addEventListener('click', async () => {
    if (!installPrompt) return;
    installPrompt.prompt(); await installPrompt.userChoice; installPrompt = null; hide();
  });
  window.addEventListener('appinstalled', hide);
})();
