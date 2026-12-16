// Movimiento de la página. Sin este archivo la página se ve completa y quieta.
(() => {
  const d = document, raiz = d.documentElement;
  const ingles = raiz.lang === 'en';
  const $ = (s, c = d) => c.querySelector(s);
  const $$ = (s, c = d) => [...c.querySelectorAll(s)];
  const limita = (v, a, b) => Math.min(b, Math.max(a, v));

  // ---- barra de progreso, cinta pegada y línea de tiempo ----
  const progreso = d.createElement('div');
  progreso.className = 'progreso';
  progreso.setAttribute('aria-hidden', 'true');
  d.body.prepend(progreso);
  const cinta = $('.cinta'), linea = $('.linea');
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
    if (linea) {
      const r = linea.getBoundingClientRect();
      linea.style.setProperty('--avance', limita((innerHeight * 0.62 - r.top) / r.height, 0, 1).toFixed(4));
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

// Recorrido local de Yapita. Solo cambia la vista, sin pedidos ni cobros.
(() => {
  const proyecto = document.getElementById('yapita');
  if (!proyecto) return;
  const en = document.documentElement.lang === 'en';
  const pasos = en ? [
    ['Table 04', 'Quarter chicken', 'Fries and salad included', 'Add to order'],
    ['Your order', '1 × Quarter chicken', 'Payment method · Cash', 'Send to kitchen'],
    ['Kitchen · Table 04', 'Order received', 'Delivery code · 482', 'Mark as ready'],
    ['Table 04', 'Your order is ready', 'Show code 482 to your server.', 'Start again']
  ] : [
    ['Mesa 04', '¼ de pollo a la brasa', 'Incluye papas y ensalada', 'Agregar al pedido'],
    ['Tu pedido', '1 × ¼ de pollo a la brasa', 'Pago en efectivo', 'Enviar a cocina'],
    ['Cocina · Mesa 04', 'Pedido recibido', 'Código de entrega · 482', 'Marcar como listo'],
    ['Mesa 04', 'Tu pedido está listo', 'Muéstrale el código 482 al mozo.', 'Volver a empezar']
  ];
  const demo = document.createElement('div');
  demo.className = 'demo-yapita';
  demo.innerHTML = `<div class="demo-marca"><strong>yapita</strong><small>${en ? 'Demo · No real orders or charges' : 'Demo · Sin pedidos ni cobros reales'}</small></div>
    <div class="ticket"><div aria-live="polite" aria-atomic="true"><small></small><strong></strong><span></span></div><button type="button"></button></div>`;
  const [titulo, plato, detalle, boton] = demo.querySelectorAll('.ticket small, .ticket strong, .ticket span, button');
  let paso = 0;
  function pintar() {
    const [vista, pedido, nota, accion] = pasos[paso];
    titulo.textContent = (paso + 1) + ' / ' + pasos.length + '   ·   ' + vista;
    plato.textContent = pedido;
    detalle.textContent = nota;
    boton.textContent = accion + (paso === pasos.length - 1 ? ' ↺' : ' →');
  }
  boton.addEventListener('click', () => {
    paso = (paso + 1) % pasos.length;
    pintar();
  });
  pintar();
  proyecto.querySelector('p').after(demo);
})();
