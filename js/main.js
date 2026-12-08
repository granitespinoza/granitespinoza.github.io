// Movimiento de la página. Sin este archivo la página se ve completa y quieta.
(() => {
  const d = document, raiz = d.documentElement;
  const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fino = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const conMov = 'IntersectionObserver' in window;
  const ingles = raiz.lang === 'en';
  const txt = ingles ? { copiar: 'Copy email', copiado: 'Email copied', error: 'Could not copy' } : { copiar: 'Copiar correo', copiado: 'Correo copiado', error: 'No se pudo copiar' };
  const $ = (s, c = d) => c.querySelector(s);
  const $$ = (s, c = d) => [...c.querySelectorAll(s)];
  const limita = (v, a, b) => Math.min(b, Math.max(a, v));

  // ---- barra de progreso, cinta pegada y línea de tiempo ----
  const progreso = d.createElement('div');
  progreso.className = 'progreso';
  progreso.setAttribute('aria-hidden', 'true');
  d.body.prepend(progreso);
  const cinta = $('.cinta'), linea = $('.linea');
  let pendiente = false;
  const alScroll = () => {
    pendiente = false;
    const total = raiz.scrollHeight - innerHeight;
    progreso.style.transform = `scaleX(${total > 0 ? scrollY / total : 0})`;
    if (cinta) cinta.classList.toggle('pegada', scrollY > 30);
    if (linea) {
      const r = linea.getBoundingClientRect();
      linea.style.setProperty('--avance', limita((innerHeight * 0.62 - r.top) / r.height, 0, 1).toFixed(4));
    }
  };
  addEventListener('scroll', () => { if (!pendiente) { pendiente = true; requestAnimationFrame(alScroll); } }, { passive: true });
  addEventListener('resize', alScroll);
  alScroll();

  // ---- enlace activo del menú ----
  const enlaces = new Map($$('.menu a').map(a => [a.getAttribute('href').slice(1), a]));
  if ('IntersectionObserver' in window) {
    const ojoMenu = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      enlaces.forEach(a => { a.classList.remove('activo'); a.removeAttribute('aria-current'); });
      const a = enlaces.get(e.target.id);
      if (a) { a.classList.add('activo'); a.setAttribute('aria-current', 'true'); }
    }), { rootMargin: '-45% 0px -50% 0px' });
    $$('main section[id], footer[id], header[id]').forEach(s => ojoMenu.observe(s));
  }

  // ---- copiar el correo ----
  const correo = $('.correo');
  if (correo && navigator.clipboard) {
    const b = d.createElement('button');
    b.type = 'button'; b.setAttribute('aria-live', 'polite'); b.className = 'copiar'; b.textContent = txt.copiar;
    b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(correo.textContent.trim()); b.textContent = txt.copiado; }
      catch { b.textContent = txt.error; }
      b.classList.add('hecho');
      setTimeout(() => { b.textContent = txt.copiar; b.classList.remove('hecho'); }, 2200);
    });
    correo.after(b);
  }

  // ---- banda de logos, armada con los logos de la sección de stack ----
  const banda = $('.banda');
  if (banda) {
    const vistos = new Set();
    const items = $$('#stack .chip').filter(c => $('img', c) && !vistos.has(c.textContent.trim()) && vistos.add(c.textContent.trim()));
    if (items.length) {
      const ul = d.createElement('ul');
      ul.className = 'pista';
      const fila = items.map(c => `<li><img src="${$('img', c).getAttribute('src')}" alt="" width="28" height="28">${c.textContent.trim()}</li>`).join('');
      ul.innerHTML = fila + fila;
      banda.append(ul);
      banda.hidden = false;
    }
  }

  if (!conMov) return;
  raiz.classList.add('mov');

  // ---- nombre letra por letra ----
  const nombre = $('.nombre');
  if (nombre) {
    nombre.setAttribute('aria-label', nombre.textContent.replace(/\s+/g, ' ').trim());
    let c = 0;
    $$(':scope > span', nombre).forEach(fila => {
      fila.setAttribute('aria-hidden', 'true');
      fila.innerHTML = fila.textContent.trim().split(/\s+/).map(p =>
        `<span class="palabra">${[...p].map(l => `<span class="letra" style="--c:${c++}">${l}</span>`).join('')}</span>`).join(' ');
    });
  }

  // ---- frase que rota en la portada ----
  const rota = $('.rota');
  if (rota) {
    const palabras = rota.dataset.palabras.split('|');
    rota.setAttribute('aria-label', palabras.join(', '));
    rota.innerHTML = `<span class="rota-pal entra" aria-hidden="true">${palabras[0]}</span>`;
    const pal = rota.firstElementChild;
    let i = 0;
    setInterval(() => {
      if (d.hidden) return;
      pal.classList.remove('entra'); pal.classList.add('sale');
      setTimeout(() => {
        i = (i + 1) % palabras.length;
        pal.textContent = palabras[i];
        pal.classList.remove('sale'); pal.classList.add('entra');
      }, 360);
    }, 2800);
  }

  // ---- entrada y salida con el scroll ----
  const grupos = [
    ['main h2, .contacto h2', 'rev-mascara'],
    ['.bajada, .hito, .dominio, .capa, .lamina, .foto, .logro, .cert, .metodo li, .cifras li, .mas-certs, .correo, .contacto .acciones', 'rev'],
  ];
  const ojo = new IntersectionObserver(es => es.forEach(e => {
    const el = e.target;
    if (e.isIntersecting && (e.intersectionRatio >= 0.14 || e.intersectionRect.height > innerHeight * 0.25)) { el.classList.add('visto'); el.classList.remove('sale'); }
    else if (!e.isIntersecting) { el.classList.remove('visto'); el.classList.toggle('sale', e.boundingClientRect.top < 0); }
  }), { threshold: [0, 0.14] });
  grupos.forEach(([sel, clase]) => $$(sel).forEach(el => {
    el.classList.add(clase);
    const hermanos = [...el.parentElement.children].filter(h => h.tagName === el.tagName);
    el.style.setProperty('--i', Math.min(hermanos.indexOf(el), 6));
    ojo.observe(el);
  }));
  $$('.capa').forEach(c => $$('.chip', c).forEach((ch, j) => ch.style.setProperty('--j', j)));

  // ---- contadores ----
  const ojoCifras = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    ojoCifras.unobserve(e.target);
    const fin = +e.target.dataset.n, t0 = performance.now(), dur = 1400;
    const paso = t => {
      const p = limita((t - t0) / dur, 0, 1);
      e.target.textContent = Math.round(fin * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(paso);
    };
    requestAnimationFrame(paso);
  }), { threshold: 0.6 });
  $$('.cifras b[data-n]').forEach(b => ojoCifras.observe(b));

  if (!fino || quieto) return;

  // ---- luz que sigue al cursor e inclinación del diagrama ----
  const portada = $('.portada'), escena = $('.escena');
  if (portada) {
    portada.addEventListener('pointermove', e => {
      const r = portada.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      portada.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
      portada.style.setProperty('--my', (y * 100).toFixed(1) + '%');
      if (escena) {
        escena.style.setProperty('--ty', ((x - 0.5) * 8).toFixed(2) + 'deg');
        escena.style.setProperty('--tx', ((0.5 - y) * 6).toFixed(2) + 'deg');
      }
    });
    portada.addEventListener('pointerleave', () => { if (escena) { escena.style.setProperty('--tx', '0deg'); escena.style.setProperty('--ty', '0deg'); } });
  }

  // ---- láminas con inclinación 3D ----
  $$('.lamina').forEach(l => {
    l.addEventListener('pointermove', e => {
      const r = l.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      l.style.setProperty('--ry', ((x - 0.5) * 5).toFixed(2) + 'deg');
      l.style.setProperty('--rx', ((0.5 - y) * 5).toFixed(2) + 'deg');
      l.style.setProperty('--gx', (x * 100).toFixed(1) + '%');
      l.style.setProperty('--gy', (y * 100).toFixed(1) + '%');
    });
    l.addEventListener('pointerleave', () => { l.style.setProperty('--rx', '0deg'); l.style.setProperty('--ry', '0deg'); });
  });

  // ---- botones magnéticos ----
  $$('.boton').forEach(b => {
    b.addEventListener('pointermove', e => {
      const r = b.getBoundingClientRect();
      b.style.translate = `${((e.clientX - r.left) / r.width - 0.5) * 10}px ${((e.clientY - r.top) / r.height - 0.5) * 8}px`;
    });
    b.addEventListener('pointerleave', () => { b.style.translate = ''; });
  });
})();
