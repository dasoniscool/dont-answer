// all the page may ask of the window: to be closed
const { contextBridge, ipcRenderer } = require('electron'); contextBridge.exposeInMainWorld('desktop', { quit: () => ipcRenderer.send('quit') });
