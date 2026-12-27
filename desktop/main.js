// Don't Answer in a window of its own. The game's files are inside; only playing with friends uses the internet.
const { app, BrowserWindow, Menu, protocol, net, session, ipcMain } = require('electron'), path = require('path'), { pathToFileURL } = require('url'), fresh = require('./fresh.js'), HOME = 'game://play/', WEB = path.join(__dirname, 'web');
app.setName("Don't Answer"); if (process.env.DONT_ANSWER_DATA) app.setPath('userData', process.env.DONT_ANSWER_DATA);
for (const [k, v] of [['force_high_performance_gpu'], ['autoplay-policy', 'no-user-gesture-required'], ['disable-background-timer-throttling'], ['disable-renderer-backgrounding'], ['disable-backgrounding-occluded-windows']]) app.commandLine.appendSwitch(k, v); // the good graphics card; and friends are not left standing when the host looks at another window
protocol.registerSchemesAsPrivileged([{ scheme: 'game', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true, codeCache: true } }]);
let win; if (!app.requestSingleInstanceLock()) app.quit(); else {
  app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
  app.whenReady().then(() => { Menu.setApplicationMenu(null);
    protocol.handle('game', q => { const u = new URL(q.url), f = path.normalize(path.join(WEB, decodeURIComponent(u.pathname === '/' ? '/index.html' : u.pathname))); return f.startsWith(WEB + path.sep) ? net.fetch(pathToFileURL(f).toString()) : new Response('', { status: 404 }); });
    const S = session.defaultSession, may = (p, d) => p === 'pointerLock' || p === 'fullscreen' || p === 'clipboard-sanitized-write' || p === 'media' && !(d?.mediaTypes || [d?.mediaType]).includes('video'), ours = u => String(u || '').startsWith('game://play'); // the microphone, never a camera
    S.setPermissionRequestHandler((w, p, done, d) => done(ours(w.getURL()) && may(p, d))); S.setPermissionCheckHandler((w, p, from, d) => ours(w?.getURL() || from) && may(p, d));
    win = new BrowserWindow({ width: 1280, height: 720, minWidth: 640, minHeight: 400, show: false, backgroundColor: '#000000', title: "Don't Answer", icon: path.join(__dirname, 'icon.ico'), autoHideMenuBar: true, webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: true, nodeIntegration: false, backgroundThrottling: false, spellcheck: false } });
    win.webContents.setWindowOpenHandler(() => ({ action: 'deny' })); win.webContents.on('will-navigate', (e, u) => { if (!ours(u)) e.preventDefault(); });
    win.webContents.on('before-input-event', (e, i) => { if (i.type === 'keyDown' && (i.key === 'F11' || i.key === 'Enter' && i.alt)) { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); } });
    win.once('ready-to-show', () => { if (process.env.DONT_ANSWER_TEST) { win.webContents.setAudioMuted(true); win.showInactive(); } else { win.setFullScreen(true); win.show(); } }); win.on('closed', () => { win = null; }); ipcMain.on('quit', () => app.quit()); fresh.ready(ipcMain, () => win); win.loadURL(HOME); });
  app.on('window-all-closed', () => app.quit()); }
