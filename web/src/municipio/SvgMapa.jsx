import { clases, fmt, t } from './util.js'

/* Mapa estático en SVG (informe para imprimir): contorno de las unidades vecinales, sin calles. */
export default function SvgMapa({ fs, p, etiquetas = 0, tam = 17 }) {
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9
  const anillos = f => (f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates)
  fs.forEach(f =>
    anillos(f).forEach(pol =>
      pol[0].forEach(([x, y]) => {
        x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y)
      }),
    ),
  )
  const kx = Math.cos((((y0 + y1) / 2) * Math.PI) / 180)
  const W = 600
  const e = W / ((x1 - x0) * kx)
  const H = Math.max(60, (y1 - y0) * e)
  const X = x => ((x - x0) * kx * e).toFixed(1)
  const Y = y => ((y1 - y) * e).toFixed(1)
  const k = clases(fs.map(f => f.properties[p]))
  const centro = pol => {
    let a = 0, cx = 0, cy = 0
    const r = pol[0]
    for (let i = 0; i < r.length - 1; i++) {
      const w = r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1]
      a += w; cx += (r[i][0] + r[i + 1][0]) * w; cy += (r[i][1] + r[i + 1][1]) * w
    }
    return a ? [cx / (3 * a), cy / (3 * a), Math.abs(a)] : [r[0][0], r[0][1], 0]
  }
  const top = [...fs].sort((a, b) => b.properties[p] - a.properties[p]).slice(0, etiquetas)
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox={`-4 -4 ${W + 8} ${(H + 8).toFixed(0)}`}
      role="img"
      aria-label="Contorno de las unidades vecinales según hogares con perfil"
    >
      {fs.map(f => (
        <path
          key={f.properties.uv}
          d={anillos(f)
            .map(pol => pol.map(r => 'M' + r.map(([x, y]) => X(x) + ' ' + Y(y)).join('L') + 'Z').join(''))
            .join('')}
          fill={k.color(f.properties[p])}
          fillRule="evenodd"
          stroke="#1d2b24"
          strokeWidth=".8"
          strokeLinejoin="round"
        >
          <title>{`${t(f.properties.nombre)}: ${fmt(f.properties[p])} hogares con perfil`}</title>
        </path>
      ))}
      {top.map((f, i) => {
        const [cx, cy] = anillos(f).map(centro).sort((a, b) => b[2] - a[2])[0]
        return (
          <g key={f.properties.uv}>
            <circle cx={X(cx)} cy={Y(cy)} r={tam} fill="#fff" stroke="#1d2b24" strokeWidth="1.5" />
            <text
              x={X(cx)}
              y={(+Y(cy) + tam * 0.38).toFixed(1)}
              textAnchor="middle"
              fontFamily="Arial,sans-serif"
              fontSize={(tam * 1.1).toFixed(0)}
              fontWeight="700"
              fill="#1d2b24"
            >
              {i + 1}
            </text>
          </g>
        )
      })}
    </svg>
  )
}
