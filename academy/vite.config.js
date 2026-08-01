import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { resolve } from 'path'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5180,
    host: true,
    allowedHosts: true,
  },
  preview: { port: 5180, host: true, allowedHosts: true },
  build: {
    rollupOptions: {
      input: {
        main: resolve(__dirname, 'index.html'),
        boards: resolve(__dirname, 'boards.html'),
      },
    },
  },
})
