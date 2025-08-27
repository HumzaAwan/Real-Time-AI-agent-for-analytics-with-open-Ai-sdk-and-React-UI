const { defineConfig } = require('vite')
const react = require('@vitejs/plugin-react')

// https://vitejs.dev/config/
module.exports = defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    host: '0.0.0.0', // This makes it accessible from other devices on your network
    open: true
  }
})
