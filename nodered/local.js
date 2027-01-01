// Chạy trực tiếp trên máy: node-red -s nodered/local.js -u <thư mục dữ liệu>
module.exports = {
  uiHost: '127.0.0.1', uiPort: 1880, flowFile: 'flows.json', credentialSecret: false,
  editorTheme: {projects: {enabled: false}, tours: false},
  telemetry: {enabled: false, updateNotification: false},
};
