import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  build: {
    // 공간별로 청크를 쪼갠다. 문을 통과할 때만 받게 하려면 이게 필요하다.
    rollupOptions: {
      output: {
        manualChunks(id) {
          const m = id.match(/src\/spaces\/([^/]+)\//)
          if (m) return `space-${m[1]}`
          if (id.includes('node_modules/three')) return 'three'
          return undefined
        },
      },
    },
  },
})
