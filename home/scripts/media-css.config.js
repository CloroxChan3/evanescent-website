import { defineConfig } from 'vite'
import tailwindcss from '@tailwindcss/vite'
import { fileURLToPath } from 'node:url'

export default defineConfig({
  plugins: [tailwindcss()],
  publicDir: false,
  build: {
    outDir: '.media-css',
    emptyOutDir: true,
    rollupOptions: {
      input: fileURLToPath(new URL('./media-ui.css', import.meta.url)),
      output: { assetFileNames: 'shadcn.[ext]' },
    },
  },
})
