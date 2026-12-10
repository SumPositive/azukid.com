// 日英共通の図解操作。丸の位置に矢印を向け、吹き出しを画像の内側に収める
(() => {
  const frames = document.querySelectorAll('.sokone-screens .shot-frame')
  const guide = document.querySelector('details#guide')
  // 前段の案内から開く場合も、図解を展開してから移動する
  const openGuide = () => {
    if (guide && window.location.hash === '#guide') guide.open = true
  }
  openGuide()
  window.addEventListener('hashchange', openGuide)
  let openAnchor = null

  function placePopover(anchor) {
    const frame = anchor.closest('.shot-frame')
    const popover = anchor.querySelector('.hotspot-popover')
    const margin = 8
    const width = Math.min(220, frame.clientWidth - margin * 2)
    const half = width / 2
    const center = Math.min(Math.max(anchor.offsetLeft, half + margin), frame.clientWidth - half - margin)
    const opensBelow = anchor.offsetTop < frame.clientHeight / 2

    popover.style.width = `${width}px`
    popover.style.setProperty('--popover-shift-x', `${center - anchor.offsetLeft}px`)
    popover.classList.toggle('is-bottom', opensBelow)
    popover.classList.toggle('is-top', !opensBelow)
  }

  function closePopover(restoreFocus = false) {
    if (!openAnchor) return
    const button = openAnchor.querySelector('.hotspot-toggle')
    openAnchor.classList.remove('is-open')
    button.setAttribute('aria-expanded', 'false')
    if (restoreFocus) button.focus()
    openAnchor = null
  }

  document.addEventListener('click', (event) => {
    if (guide && event.target.closest('.pop-hero a[href="#guide"]')) guide.open = true
    const button = event.target.closest('.sokone-screens .hotspot-toggle')
    if (!button) {
      if (!event.target.closest('.hotspot-popover')) closePopover()
      return
    }

    const anchor = button.closest('.hotspot-anchor')
    const wasOpen = anchor === openAnchor
    closePopover()
    if (wasOpen) return
    openAnchor = anchor
    placePopover(anchor)
    anchor.classList.add('is-open')
    button.setAttribute('aria-expanded', 'true')
  })

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') closePopover(true)
  })

  window.addEventListener('resize', () => {
    if (openAnchor) placePopover(openAnchor)
  })

  // 座標調整用の目盛りは、指定されたときだけ画像に重ねる
  if (new URLSearchParams(window.location.search).get('grid') !== '1') return
  for (const frame of frames) {
    const grid = document.createElement('div')
    grid.className = 'debug-coordinate-grid'
    grid.setAttribute('aria-hidden', 'true')
    for (const [axis, count, edge] of [['x', 10, 'left'], ['y', 20, 'top']]) {
      for (let index = 0; index <= count; index += 1) {
        const label = document.createElement('span')
        label.className = `debug-coordinate-label is-${axis}`
        if (index === 0) label.classList.add('is-start')
        if (index === count) label.classList.add('is-end')
        label.style[edge] = `${index * 100 / count}%`
        label.textContent = axis.toUpperCase() + index
        grid.appendChild(label)
      }
    }
    frame.appendChild(grid)
  }
})()
