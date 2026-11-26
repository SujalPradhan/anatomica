import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': process.env.GUIDE_PROXY ?? 'http://localhost:8787',
    },
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (/node_modules\/(react|react-dom|scheduler|zustand|use-sync-external-store)\//.test(id)) return 'vendor'
          if (id.includes('node_modules/three/') || id.includes('three-stdlib')) return 'three'
          if (id.includes('postprocessing') || id.includes('n8ao')) return 'postfx'
          if (id.includes('@react-three') || id.includes('node_modules/drei') || id.includes('meshline') || id.includes('troika')) return 'r3f'
        },
      },
    },
  },
})
