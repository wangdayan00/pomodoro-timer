const { contextBridge, ipcRenderer } = require('electron');
contextBridge({
  getData: () => ipcRenderer.invoke('get-data'),
  saveData: (data) => ipcRenderer.invoke('save-data', data),
  showNotification: (opts) => ipcRenderer.invoke('show-notification', opts)
});
