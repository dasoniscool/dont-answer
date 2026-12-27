// all the page may ask of the window: to be closed, whether there is a newer game, and to fetch it
const { contextBridge, ipcRenderer } = require('electron'); contextBridge.exposeInMainWorld('desktop', { quit: () => ipcRenderer.send('quit'), news: () => ipcRenderer.invoke('news'), update: () => ipcRenderer.invoke('update'), onProgress: f => ipcRenderer.on('progress', (e, p) => f(p)) });
