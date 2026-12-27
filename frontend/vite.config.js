import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '^/(api|docs|openapi[.]json)': {
        target: 'http://127.0.0.1:8000',
        // The login challenge must use the browser's host and port.
        changeOrigin: false,
      },
    },
  },
})
