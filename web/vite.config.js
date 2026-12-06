import { resolve } from 'node:path'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Tres páginas independientes (cada una con su propio CSS), igual que las rutas del servidor:
//   /           orientador de subsidios
//   /habita     portal del vecino
//   /municipio  panel municipal
const rutasLimpias = {
  name: 'rutas-limpias',
  configureServer(server) {
    server.middlewares.use((req, _res, next) => {
      const [ruta, consulta] = req.url.split('?')
      if (ruta === '/habita' || ruta === '/municipio') req.url = `${ruta}.html${consulta ? '?' + consulta : ''}`
      next()
    })
  },
}

export default defineConfig({
  plugins: [react(), rutasLimpias],
  server: { proxy: { '/api': 'http://127.0.0.1:8000' } },
  build: {
    rollupOptions: {
      input: {
        orientador: resolve(import.meta.dirname, 'index.html'),
        habita: resolve(import.meta.dirname, 'habita.html'),
        municipio: resolve(import.meta.dirname, 'municipio.html'),
      },
    },
  },
})
