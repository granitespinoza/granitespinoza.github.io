// Movimiento de la página. Sin este archivo la página se ve completa y quieta.
(() => {
  const d = document, raiz = d.documentElement;
  const ingles = raiz.lang === 'en';
  const $ = (s, c = d) => c.querySelector(s);
  const $$ = (s, c = d) => [...c.querySelectorAll(s)];


  // ---- barra de progreso, cinta pegada y línea de tiempo ----
  const progreso = d.createElement('div');
  progreso.className = 'progreso';
  progreso.setAttribute('aria-hidden', 'true');
  d.body.prepend(progreso);
  const cinta = $('.cinta');
  const herramientas = $('.lista-stack');
  if (herramientas && matchMedia('(max-width: 650px)').matches) herramientas.open = false;
  // Una sola fuente para las herramientas por categoría y la cinta de portada.
  const rol = $('.perfil .rol');
  const grupos = $$('.capas .chips').map(lista => $$('.chip', lista));
  if (rol && grupos.length) {
    const banda = d.createElement('div');
    banda.className = 'banda-tech';
    const ventana = d.createElement('div');
    ventana.className = 'ventana-tech';
    ventana.setAttribute('aria-hidden', 'true');
    const pista = d.createElement('div');
    pista.className = 'pista-tech';
    const fila = d.createElement('ul');
    const nombres = new Set();
    // Intercalar categorías para que se vean varias incluso en pantallas pequeñas.
    for (let i = 0; i < Math.max(...grupos.map(g => g.length)); i++) {
      for (const grupo of grupos) {
        const item = grupo[i];
        if (!item || nombres.has(item.textContent.trim())) continue;
        nombres.add(item.textContent.trim());
        fila.append(item.cloneNode(true));
      }
    }
    pista.append(fila, fila.cloneNode(true));
    ventana.append(pista);
    const control = d.createElement('button');
    control.type = 'button';
    const preferencia = matchMedia('(prefers-reduced-motion: reduce)');
    function pausar(pausa) {
      banda.classList.toggle('pausada', pausa);
      control.title = pausa
        ? (ingles ? 'Play technology carousel' : 'Reproducir cinta de tecnologías')
        : (ingles ? 'Pause technology carousel' : 'Pausar cinta de tecnologías');
      control.setAttribute('aria-label', control.title);
    }
    function ajustarVelocidad() {
      pista.style.animationDuration = preferencia.matches ? '150s' : '78s';
    }
    ajustarVelocidad();
    preferencia.addEventListener('change', ajustarVelocidad);
    let detenida = false;
    try { detenida = localStorage.getItem('banda-pausada') === '1'; } catch {}
    pausar(detenida);
    control.addEventListener('click', () => {
      detenida = !detenida;
      pausar(detenida);
      try { localStorage.setItem('banda-pausada', detenida ? '1' : '0'); } catch {}
    });
    banda.append(ventana, control);
    rol.after(banda);
  }
  $$('.empleo').forEach(nodo => nodo.addEventListener('toggle', () => {
    if (!nodo.open) return;
    const ficha = $('.ficha', nodo);
    if (ficha.getBoundingClientRect().bottom > innerHeight) {
      ficha.scrollIntoView({block: 'nearest'});
    }
  }));
  const menu = $('.menu');
  const idioma = $('a[hreflang]', menu);
  const enlaces = $$('a[href^="#"]', menu);
  const destinos = enlaces.map(a => d.getElementById(a.hash.slice(1)));
  const movil = matchMedia('(max-width: 700px)');
  const control = d.createElement('button');
  control.type = 'button';
  control.className = 'abrir-menu';
  menu.id = 'secciones';
  control.setAttribute('aria-controls', menu.id);
  const mostrar = abierto => {
    control.setAttribute('aria-expanded', String(abierto));
    control.textContent = abierto ? (ingles ? 'Close' : 'Cerrar') : (ingles ? 'Menu' : 'Menú');
  };
  mostrar(false);
  menu.before(control);
  cinta.classList.add('interactiva');
  control.addEventListener('click', () => mostrar(control.getAttribute('aria-expanded') !== 'true'));
  menu.addEventListener('click', e => {
    if (e.target.closest('a')) mostrar(false);
  });
  d.addEventListener('keydown', e => {
    if (e.key === 'Escape' && control.getAttribute('aria-expanded') === 'true') {
      mostrar(false);
      control.focus();
    }
  });
  for (const evento of ['click', 'focusin']) {
    d.addEventListener(evento, e => {
      if (!cinta.contains(e.target) || e.target.closest('.marca')) mostrar(false);
    });
  }
  movil.addEventListener('change', () => mostrar(false));

  // Mantener el proyecto o la sección al cambiar de idioma.
  const secciones = $$('section[id], footer[id]');
  const yapita = $('#yapita');
  idioma.setAttribute('aria-label', ingles ? 'Español' : 'English');
  let activo = null;
  let pendiente = false;
  const alScroll = () => {
    pendiente = false;
    const total = raiz.scrollHeight - innerHeight;
    progreso.style.transform = `scaleX(${total > 0 ? scrollY / total : 0})`;
    if (cinta) cinta.classList.toggle('pegada', scrollY > 30);
    const limite = cinta.offsetHeight + 32;
    const actual = scrollY + innerHeight >= raiz.scrollHeight - 2
      ? $('#contacto')
      : secciones.find(el => {
          const r = el.getBoundingClientRect();
          return r.top <= limite && r.bottom > limite;
        });
    const proyecto = yapita.getBoundingClientRect();
    const destino = proyecto.top <= limite && proyecto.bottom > limite ? yapita : actual;
    const hash = destino ? '#' + destino.id : '';
    if (idioma.hash !== hash) idioma.hash = hash;
    if (actual !== activo) {
      activo = actual;
      enlaces.forEach((a, i) => {
        if (destinos[i] === activo) a.setAttribute('aria-current', 'location');
        else a.removeAttribute('aria-current');
      });
    }

  };
  addEventListener('scroll', () => { if (!pendiente) { pendiente = true; requestAnimationFrame(alScroll); } }, { passive: true });
  addEventListener('resize', alScroll);
  addEventListener('pageshow', alScroll);
  alScroll();

  // El enlace mailto sigue operativo aunque el navegador deniegue la copia.
  const correo = $('.correo');
  if (correo) {
    const boton = d.createElement('button');
    boton.type = 'button';
    boton.className = 'copiar';
    boton.setAttribute('aria-live', 'polite');
    const copiar = ingles ? 'Copy email' : 'Copiar correo';
    boton.textContent = copiar;
    let reinicio;
    boton.addEventListener('click', async () => {
      clearTimeout(reinicio);
      try {
        await navigator.clipboard.writeText(correo.textContent.trim());
        boton.textContent = ingles ? 'Email copied' : 'Correo copiado';
      } catch {
        const rango = d.createRange();
        rango.selectNodeContents(correo);
        const seleccion = window.getSelection();
        seleccion.removeAllRanges();
        seleccion.addRange(rango);
        boton.textContent = ingles ? 'Email selected. Copy manually' : 'Correo seleccionado. Copia manualmente';
      }
      reinicio = setTimeout(() => { boton.textContent = copiar; }, 4000);
    });
    correo.after(boton);
  }
})();
