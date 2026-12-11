'use strict'

const ORDERS = ['ikj', 'kij', 'ijk', 'jik', 'jki', 'kji']
const INNER = {
  ikj: 'j, along rows of C and B',
  kij: 'j, along rows of C and B',
  ijk: 'k, along a row of A, down a column of B',
  jik: 'k, along a row of A, down a column of B',
  jki: 'i, down columns of C and A',
  kji: 'i, down columns of C and A',
}
const STYLE = {
  ikj: { color: '#1d3fbf', width: 3 },
  kij: { color: '#1d3fbf', width: 2, dash: '6 4' },
  ijk: { color: '#6e7a94', width: 2 },
  jik: { color: '#6e7a94', width: 2, dash: '6 4' },
  jki: { color: '#a5b0c6', width: 2 },
  kji: { color: '#a5b0c6', width: 2, dash: '6 4' },
}
// The processor's caches, as stated in the project report; a level "holds" the matrices when 3·N²·8 bytes fit.
const CACHES = [
  { name: 'L1', bytes: 32 * 1024, label: 'L1, 32 KB' },
  { name: 'L2', bytes: 512 * 1024, label: 'L2, 512 KB' },
  { name: 'L3', bytes: 8 * 1024 * 1024, label: 'L3, 8 MB' },
]

const $ = (id) => document.getElementById(id)
const NS = 'http://www.w3.org/2000/svg'
const el = (tag, attrs = {}, text) => {
  const e = document.createElementNS(NS, tag)
  for (const [k, v] of Object.entries(attrs)) if (v !== undefined) e.setAttribute(k, v)
  if (text !== undefined) e.textContent = text
  return e
}
const workingSet = (n) => 3 * n * n * 8
const sizeAt = (bytes) => Math.sqrt(bytes / 24)
const bytes = (b) => (b < 1024 * 1024 ? `${Math.round(b / 1024)} KB` : `${(b / 1024 / 1024).toFixed(b < 10 * 1024 * 1024 ? 1 : 0)} MB`)
function duration(ms) {
  if (ms < 1) return `${(ms * 1000).toPrecision(3)} µs`
  if (ms < 1000) return `${ms < 10 ? ms.toFixed(2) : ms < 100 ? ms.toFixed(1) : Math.round(ms)} ms`
  return `${(ms / 1000).toFixed(2)} s`
}
const times = (x) => (x < 10 ? x.toFixed(1) : Math.round(x).toLocaleString('en-US')) + '×'

let DATA
const state = { view: 'gflops', focus: null, size: 512 }

function value(order, n, view = state.view) {
  const r = DATA.orders[order][String(n)]
  if (view === 'gflops') return r.gflops
  if (view === 'ms') return r.ms
  const fastest = Math.min(...ORDERS.map((o) => DATA.orders[o][String(n)].ms))
  return r.ms / fastest
}
const fmt = (v, view = state.view) => (view === 'gflops' ? `${v.toFixed(2)} GFLOP/s` : view === 'ms' ? duration(v) : times(v))

/* ---------- Figure 1 ---------- */

const W = 760
const H = 440
const M = { l: 58, r: 52, t: 34, b: 50 }

function scales() {
  const x = (n) => M.l + ((Math.log2(n) - 4) / 6) * (W - M.l - M.r)
  if (state.view === 'gflops') {
    const y = (v) => M.t + (1 - v / 10) * (H - M.t - M.b)
    return { x, y, ticks: [0, 2, 4, 6, 8, 10].map((v) => [v, String(v)]), unit: 'GFLOP/s' }
  }
  if (state.view === 'ms') {
    const y = (v) => M.t + (1 - (Math.log10(v) + 3) / 8) * (H - M.t - M.b)
    const labels = ['1 µs', '10 µs', '100 µs', '1 ms', '10 ms', '100 ms', '1 s', '10 s', '100 s']
    return { x, y, ticks: labels.map((l, i) => [10 ** (i - 3), l]), unit: 'Time per multiplication' }
  }
  const y = (v) => M.t + (1 - Math.log10(v) / Math.log10(200)) * (H - M.t - M.b)
  return { x, y, ticks: [1, 2, 5, 10, 20, 50, 100, 200].map((v) => [v, `${v}×`]), unit: 'Times slower than the fastest order' }
}

const CAPTIONS = {
  gflops: 'Figure 1. Throughput of the six loop orders by matrix size. Shading: the smallest cache that holds the three matrices.',
  ms: 'Figure 1. Time for one multiplication, on a logarithmic scale. The work grows as N³; the column-walking orders grow faster.',
  gap: 'Figure 1. How many times slower each order is than the fastest one at the same size, on a logarithmic scale.',
}

function drawChart() {
  const { x, y, ticks, unit } = scales()
  const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': `${unit} of the six loop orders, N = 16 to 1024` })
  const top = M.t
  const bottom = H - M.b
  const edges = [16, ...CACHES.map((c) => sizeAt(c.bytes)), 1024]
  const bands = ['--band-1', '--band-2', '--band-3', '--band-4']
  const names = [...CACHES.map((c) => c.label), 'Main memory']
  edges.slice(0, -1).forEach((e, i) => {
    const x0 = x(Math.max(16, e))
    const x1 = x(Math.min(1024, edges[i + 1]))
    svg.append(el('rect', { x: x0, y: top, width: x1 - x0, height: bottom - top, fill: `var(${bands[i]})` }))
    svg.append(el('rect', { x: x0, y: top - 26, width: x1 - x0, height: 26, fill: `var(${bands[i]})` }))
    svg.append(el('text', { x: x0 + 8, y: top - 9, class: 'band-label' }, names[i]))
  })
  for (const [v, label] of ticks) {
    svg.append(el('line', { x1: M.l, x2: W - M.r, y1: y(v), y2: y(v), class: 'grid' }))
    svg.append(el('text', { x: M.l - 10, y: y(v) + 4, class: 'axis', 'text-anchor': 'end' }, label))
  }
  for (const n of DATA.sizes) svg.append(el('text', { x: x(n), y: bottom + 20, class: 'axis', 'text-anchor': 'middle' }, String(n)))
  svg.append(el('text', { x: (M.l + W - M.r) / 2, y: H - 6, class: 'axis', 'text-anchor': 'middle' }, 'Matrix size N (three N × N matrices of doubles)'))

  const ends = []
  for (const o of ORDERS) {
    const s = STYLE[o]
    const pts = DATA.sizes.map((n) => `${x(n).toFixed(1)},${y(value(o, n)).toFixed(1)}`).join(' ')
    const line = el('polyline', { points: pts, class: 'line', stroke: s.color, 'stroke-width': s.width, 'stroke-dasharray': s.dash, 'data-o': o })
    svg.append(line)
    ends.push({ o, y: y(value(o, 1024)) })
  }
  // Labels at the right end, pushed apart so they never overlap.
  ends.sort((a, b) => a.y - b.y)
  for (let i = 1; i < ends.length; i++) ends[i].y = Math.max(ends[i].y, ends[i - 1].y + 14)
  const floor = bottom - 4
  for (let i = ends.length - 1; i >= 0; i--) ends[i].y = Math.min(ends[i].y, i === ends.length - 1 ? floor : ends[i + 1].y - 14)
  for (const e of ends) {
    const t = el('text', { x: W - M.r + 8, y: e.y + 4, class: 'end', fill: STYLE[e.o].color, 'data-o': e.o, style: 'cursor:pointer' }, e.o)
    svg.append(t)
  }
  if (state.view === 'gflops') {
    const best = DATA.orders.ikj['128'].gflops
    svg.append(el('circle', { cx: x(128), cy: y(best), r: 5, fill: '#1d3fbf', class: 'dot', 'data-o': 'ikj' }))
    svg.append(el('text', { x: x(128) - 10, y: y(best) - 10, class: 'end', fill: '#1d3fbf', 'data-o': 'ikj', 'text-anchor': 'end' }, `${best.toFixed(2)} GFLOP/s, ikj at N = 128`))
  }
  const cross = el('line', { y1: top, y2: bottom, class: 'cross', visibility: 'hidden' })
  svg.append(cross)
  const dots = el('g')
  svg.append(dots)

  const box = $('chart')
  box.replaceChildren(svg)
  box.classList.toggle('focus', Boolean(state.focus))
  for (const node of svg.querySelectorAll('[data-o]')) node.classList.toggle('on', node.dataset.o === state.focus)

  const nearest = (evt) => {
    const p = svg.createSVGPoint()
    p.x = evt.clientX
    p.y = evt.clientY
    const at = p.matrixTransform(svg.getScreenCTM().inverse())
    return DATA.sizes.reduce((a, n) => (Math.abs(x(n) - at.x) < Math.abs(x(a) - at.x) ? n : a), DATA.sizes[0])
  }
  const show = (n) => {
    cross.setAttribute('x1', x(n))
    cross.setAttribute('x2', x(n))
    cross.setAttribute('visibility', 'visible')
    dots.replaceChildren(...ORDERS.map((o) => el('circle', { cx: x(n), cy: y(value(o, n)), r: 4, fill: STYLE[o].color, class: 'dot', 'data-o': o })))
    for (const d of dots.children) d.classList.toggle('on', d.dataset.o === state.focus)
    readout(n)
  }
  svg.addEventListener('pointermove', (e) => show(nearest(e)))
  svg.addEventListener('pointerleave', () => {
    cross.setAttribute('visibility', 'hidden')
    dots.replaceChildren()
    readout(null)
  })
  svg.addEventListener('click', (e) => {
    const o = e.target.dataset && e.target.dataset.o
    state.focus = o && o !== state.focus ? o : null
    drawChart()
  })
  readout(null)
}

function readout(n) {
  const box = $('readout')
  if (n === null) {
    box.textContent = 'Point at the chart to read every order at one size; click a line to single it out.'
    return
  }
  const ranked = [...ORDERS].sort((a, b) => DATA.orders[a][String(n)].ms - DATA.orders[b][String(n)].ms)
  box.innerHTML = `<span><b>N = ${n}</b>, ${bytes(workingSet(n))}</span>` + ranked.map((o) => `<span><b>${o}</b> ${fmt(value(o, n))}</span>`).join('')
}

/* ---------- Figure 2 ---------- */

const ROWS = 8
const COLS = 16
const LINE = 8 // doubles per 64-byte cache line
const CELL = 22
const WALKS = {
  row: Array.from({ length: 8 }, (_, i) => [2, i]),
  col: Array.from({ length: 8 }, (_, i) => [i, 3]),
}
const walk = { kind: 'row', step: 0, timer: null }

function drawGrid() {
  const svg = $('grid')
  const path = WALKS[walk.kind].slice(0, walk.step)
  const read = new Set(path.map(([r, c]) => `${r},${c}`))
  const lines = new Set(path.map(([r, c]) => `${r},${Math.floor(c / LINE)}`))
  const nodes = []
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      const cls = read.has(`${r},${c}`) ? 'cell read' : lines.has(`${r},${Math.floor(c / LINE)}`) ? 'cell loaded' : 'cell'
      nodes.push(el('rect', { x: c * CELL + 1, y: r * CELL + 3, width: CELL - 2, height: CELL - 2, class: cls }))
    }
  }
  nodes.push(el('line', { x1: LINE * CELL, x2: LINE * CELL, y1: 1, y2: ROWS * CELL + 5, class: 'line-edge' }))
  if (path.length > 1) {
    nodes.push(el('polyline', { points: path.map(([r, c]) => `${c * CELL + CELL / 2},${r * CELL + 3 + CELL / 2}`).join(' '), class: 'path' }))
  }
  svg.replaceChildren(...nodes)
  $('read').textContent = path.length
  $('lines').textContent = lines.size
  $('lines-word').textContent = lines.size === 1 ? 'cache line loaded' : 'cache lines loaded'
  $('used').textContent = lines.size ? `${Math.round((path.length / (lines.size * LINE)) * 100)} %` : '–'
}

function runWalk(kind) {
  clearInterval(walk.timer)
  walk.kind = kind
  for (const b of document.querySelectorAll('[data-walk]')) b.setAttribute('aria-pressed', String(b.dataset.walk === kind))
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    walk.step = WALKS[kind].length
    drawGrid()
    return
  }
  walk.step = 0
  drawGrid()
  walk.timer = setInterval(() => {
    walk.step += 1
    drawGrid()
    if (walk.step >= WALKS[kind].length) clearInterval(walk.timer)
  }, 380)
}

/* ---------- the table ---------- */

function drawTable() {
  const n = state.size
  const ws = workingSet(n)
  const holder = CACHES.find((c) => ws <= c.bytes)
  $('table-sub').textContent =
    `N = ${n}: the three matrices take ${bytes(ws)}, ` +
    (holder ? `which fits in the ${holder.label.replace(', ', ' cache of ')}.` : 'more than the 8 MB L3 cache: they live in main memory.') +
    ` ${(2 * n ** 3).toLocaleString('en-US')} floating-point operations per multiplication, whatever the order.`
  const ranked = [...ORDERS].sort((a, b) => DATA.orders[a][String(n)].ms - DATA.orders[b][String(n)].ms)
  const fastest = DATA.orders[ranked[0]][String(n)].ms
  const maxGap = Math.log10(DATA.orders[ranked[ranked.length - 1]][String(n)].ms / fastest) || 1
  let html = '<thead><tr><th>Order</th><th>Innermost loop moves</th><th>Time per multiplication</th><th>GFLOP/s</th><th>Slower than fastest</th><th class="hide-narrow">Runs</th></tr></thead><tbody>'
  ranked.forEach((o, i) => {
    const r = DATA.orders[o][String(n)]
    const gap = r.ms / fastest
    const w = 4 + (Math.log10(gap) / maxGap) * 110
    html += `<tr class="${i === 0 ? 'best' : ''}"><td>${o}</td><td>${INNER[o]}</td><td>${duration(r.ms)}</td><td>${r.gflops.toFixed(2)}</td>
      <td><span class="bar" style="width:${w.toFixed(0)}px"></span>${i === 0 ? 'fastest' : times(gap)}</td><td class="hide-narrow">${r.runs}</td></tr>`
  })
  $('orders').innerHTML = html + '</tbody>'
  for (const b of $('sizes').children) b.setAttribute('aria-pressed', String(Number(b.dataset.n) === n))
}

/* ---------- wiring ---------- */

async function main() {
  DATA = await (await fetch('data.json')).json()
  $('runs').textContent = DATA.runs
  for (const n of DATA.sizes) {
    const b = document.createElement('button')
    b.type = 'button'
    b.dataset.n = n
    b.textContent = `N = ${n}`
    $('sizes').append(b)
  }
  $('sizes').addEventListener('click', (e) => {
    const b = e.target.closest('button')
    if (!b) return
    state.size = Number(b.dataset.n)
    drawTable()
  })
  for (const b of document.querySelectorAll('[data-view]')) {
    b.addEventListener('click', () => {
      state.view = b.dataset.view
      for (const o of document.querySelectorAll('[data-view]')) o.setAttribute('aria-pressed', String(o === b))
      $('caption').textContent = CAPTIONS[state.view]
      drawChart()
    })
  }
  for (const b of document.querySelectorAll('[data-walk]')) b.addEventListener('click', () => runWalk(b.dataset.walk))
  drawChart()
  drawTable()
  drawGrid()
  // Figure 2 plays once when it comes into view.
  new IntersectionObserver((entries, obs) => {
    if (entries.some((e) => e.isIntersecting)) {
      runWalk('row')
      obs.disconnect()
    }
  }, { threshold: 0.5 }).observe($('grid'))
}

main().catch((e) => {
  $('readout').textContent = `The measurements could not be loaded: ${e.message}`
})
