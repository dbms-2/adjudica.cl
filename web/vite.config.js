import { resolve } from 'node:path'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Una sola página: el portal (vecino y oficina), que el servidor publica en la raíz.
// En desarrollo, / y /habita abren habita.html.
const rutasLimpias = {
  name: 'rutas-limpias',
  configureServer(server) {
    server.middlewares.use((req, _res, next) => {
      const [ruta, consulta] = req.url.split('?')
      if (ruta === '/' || ruta === '/habita') req.url = `/habita.html${consulta ? '?' + consulta : ''}`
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
        habita: resolve(import.meta.dirname, 'habita.html'),
      },
    },
  },
})
