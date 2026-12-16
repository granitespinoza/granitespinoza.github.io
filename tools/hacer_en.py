"""Genera en/index.html (versión en inglés) a partir de index.html y agrega hreflang a ambas.

Uso: python tools/hacer_en.py   (desde la raíz del sitio)
Cada par (es, en) debe existir en index.html; los que falten se listan y el script sale con código 1.
"""
import datetime
import json
import pathlib
import re
import sys

R = pathlib.Path(__file__).resolve().parents[1]
ES = (R / "index.html").read_text(encoding="utf-8")
BASE = "https://granitespinoza.github.io/"

ALTERNOS = (
    f'<link rel="alternate" hreflang="es" href="{BASE}">\n'
    f'<link rel="alternate" hreflang="en" href="{BASE}en/">\n'
    f'<link rel="alternate" hreflang="x-default" href="{BASE}en/">\n'
)

PARES = [
    ('Yapita · Piloto de 3 meses', 'Yapita · Three-month pilot'),
    ('Del QR de la mesa a la cocina', 'From table QR code to kitchen'),
    ('Ver mi trayectoria en un diagrama', 'Explore my career in a diagram'),
    ('<h3>Agent Relay: relevos auditables entre agentes de IA</h3>', '<h3>Agent Relay: auditable handoffs between AI agents</h3>'),
    ('<p>Claude Code supervisa a un agente de ChatGPT con archivos de estado JSON, un vigilante que no gasta tokens y un ciclo de reglas que se corrige con señales externas. Sin enviar nada sin aprobación humana.</p>',
     '<p>Claude Code supervises a ChatGPT agent through JSON state files, a watcher that spends no tokens and a rules loop corrected by external signals. Nothing is sent without human approval.</p>'),
    ('<b>Contexto</b>Proyecto propio, diciembre de 2026', '<b>Context</b>Personal project, December 2026'),
    ('<a href="/proyectos/agent-relay/">Ver el caso</a>', '<a href="/en/projects/agent-relay/">Read the agent-relay case study</a>'),
    ('"Agentes de IA", "Sistemas multiagente", ', '"AI agents", "Multi-agent systems", '),
    ('        <p class="rol">Desarrollador de software · Pagos y API</p>\n        <p class="intro">En Wellnet desarrollo sistemas de pago y facturación. Fundé <a href="#yapita">Yapita</a> para que los clientes de restaurantes puedan pedir y pagar desde su mesa.</p>\n        <div class="acciones">\n          <a class="boton principal" href="#contacto">Hablemos de tu proyecto</a>\n          <a class="boton" href="#proyectos">Ver proyectos</a>\n          <a class="cv" href="/cv/Granit_Espinoza_CV_ES.pdf" download>Descargar CV (PDF)</a>\n        </div>', '        <p class="rol">Software engineer · Payments and APIs</p>\n        <p class="intro">I build billing and payment systems at Wellnet. I founded <a href="#yapita">Yapita</a> so restaurant guests can order and pay from their table.</p>\n        <div class="acciones">\n          <a class="boton principal" href="#contacto">Discuss your project</a>\n          <a class="boton" href="#proyectos">View projects</a>\n          <a class="cv" href="/cv/Granit_Espinoza_CV_EN.pdf" download>Download résumé (PDF)</a>\n        </div>'),
    ('<h2>Experiencia profesional</h2>', '<h2>Experience</h2>'),
    ('Desarrollo de software para equipos de salud digital, bienestar y servicios.', 'Software for digital health, wellness and services teams.'),
    ('Granit Espinoza Salazar | Desarrollo de software en Perú', 'Granit Espinoza Salazar | Software Engineer in Peru'),
    ('Desarrollador de software en Lima, Perú. Integro pagos y facturación en Wellnet y fundé Yapita, un sistema de pedidos por QR para restaurantes.', 'Software engineer in Lima, Peru. I build billing and payment integrations at Wellnet and founded Yapita, a QR ordering system for restaurants.'),
    ('granit-es.jpg', 'granit-en.jpg'),
    ('Trabajo remoto · Lima, Perú', 'Remote · Lima, Peru'),
    ('<html lang="es">', '<html lang="en">'),
    (f'<link rel="canonical" href="{BASE}">', f'<link rel="canonical" href="{BASE}en/">'),
    (f'<meta property="og:url" content="{BASE}">', f'<meta property="og:url" content="{BASE}en/">'),
    ('content="Granit Espinoza Salazar, desarrollador de software en Lima, Perú. +51 900 585 116"', 'content="Granit Espinoza Salazar, software developer in Lima, Peru. +51 900 585 116"'),
    ('content="es_PE"', 'content="en_US"'),
    ('<a class="salto" href="#contenido">Saltar al contenido</a>', '<a class="salto" href="#contenido">Skip to content</a>'),
    ('aria-label="Secciones"', 'aria-label="Sections"'),
    ('<a href="#servicios">Servicios</a><a href="#proyectos">Proyectos</a><a href="#experiencia">Experiencia</a><a href="#stack">Stack</a><a href="#contacto">Contacto</a><a href="/en/" hreflang="en" lang="en">EN</a>', '<a href="#servicios">Services</a><a href="#proyectos">Projects</a><a href="#experiencia">Experience</a><a href="#stack">Stack</a><a href="#contacto">Contact</a><a href="/" hreflang="es" lang="es">ES</a>'),
    ('        <article class="lamina destacada" id="yapita">\n          <div class="cabeza-lamina"><h3>Yapita · Pedidos y pagos por QR</h3></div>\n          <p>Fundé Yapita para que los comensales puedan pedir y pagar desde la mesa. Escanean un QR, eligen sus platos y reciben un código que el equipo verifica al entregar el pedido. Cerré un piloto pagado de tres meses con una pollería de Surco.</p>\n          <div class="rotulo"><div><b>Proyecto comercial</b>Restaurantes en Lima</div><div><a href="#contacto">Consultar por Yapita</a></div></div>\n        </article>', '        <article class="lamina destacada" id="yapita">\n          <div class="cabeza-lamina"><h3>Yapita · QR ordering and payments</h3></div>\n          <p>I founded Yapita so diners can order and pay from their table. They scan a QR code, choose their dishes and receive a code that staff check when serving the order. I secured a three-month paid pilot with a restaurant in Surco, Lima.</p>\n          <div class="rotulo"><div><b>Commercial project</b>Restaurants in Lima</div><div><a href="#contacto">Ask about Yapita</a></div></div>\n        </article>'),
    ('Diagrama de contexto de Granit Espinoza Salazar con Wellnet, Psicogni, Glucky Health, UTEC y NASA Space Apps.',
     'Context diagram of Granit Espinoza Salazar with Wellnet, Psicogni, Glucky Health, UTEC and NASA Space Apps.'),
    ('Diagrama de contexto de Granit Espinoza Salazar', 'Context diagram of Granit Espinoza Salazar'),
    ('Lidera producto y arquitectura en Psicogni, desarrolla el backend de Wellnet, desarrolló módulos clínicos en Glucky Health, estudia Ingeniería de Software en UTEC y compitió en NASA Space Apps Challenge 2026.',
     'Leads product and architecture at Psicogni, builds the backend at Wellnet, built clinical modules at Glucky Health, studies Software Engineering at UTEC and competed in NASA Space Apps Challenge 2026.'),
    ('Lidera producto y arquitectura', 'Leads product and architecture'),
    ('Desarrolla el backend', 'Builds the backend'),
    ('Compitió en 2026', 'Competed in 2026'),
    ('Estudia Ingeniería de Software', 'Studies Software Engineering'),
    ('Desarrolló módulos clínicos', 'Built clinical modules'),
    ('[Startup B2B, actual]', '[B2B startup, current]'),
    ('[Salud digital]', '[Digital health]'),
    ('[Hackatón, 2026]', '[Hackathon, 2026]'),
    ('[Universidad]', '[University]'),
    ('[Persona]', '[Person]'),
    ('Mi contexto, dibujado como un diagrama C4', 'My context, drawn as a C4 diagram'),
    ('startups donde construí producto', 'startups where I built product'),
    ('repositorios públicos en GitHub', 'public repositories on GitHub'),
    ('<span>certificaciones</span>', '<span>certifications</span>'),
    ('escenarios de API probados en Qolqe', 'API scenarios tested in Qolqe'),
    ('Jul 2026 a hoy', 'Jul 2026 to present'),
    ('Ene 2026 a hoy', 'Jan 2026 to present'),
    ('Dic 2025 a oct 2026', 'Dec 2025 to Oct 2026'),
    ('<h3>Desarrollador full stack freelance</h3>', '<h3>Freelance full stack developer</h3>'),
    ('Proyectos por encargo para clientes, remoto y en Huánuco', 'Client projects, remote and in Huánuco, Peru'),
    ('Glucky Health (jun a oct 2026), salud digital para centros médicos de LATAM: desarrollé el módulo de información clínica y seguimiento de pacientes en un monorepo TypeScript con Node.js, Express y PostgreSQL con Drizzle ORM, con automatizaciones y mensajería por WhatsApp.', 'Glucky Health (Jun to Oct 2026), digital health for medical centers in Latin America: built the clinical records and patient follow-up module in a TypeScript monorepo with Node.js, Express and PostgreSQL with Drizzle ORM, plus WhatsApp automations and messaging.'),
    ('Jaramillo &amp; Asociados (dic 2025), firma legal de Huánuco: diseñé y desarrollé su web oficial,', 'Jaramillo &amp; Asociados (Dec 2025), law firm in Huánuco: designed and built its official website,'),
    ('con React, Vite y TypeScript, publicada en Vercel.', 'with React, Vite and TypeScript, deployed on Vercel.'),
    ('Dic 2025', 'Dec 2025'),
    ('Wellnet, bienestar corporativo B2B en Ecuador (remoto)', 'Wellnet, B2B corporate wellness in Ecuador (remote)'),
    ('Implemento funcionalidades del backend con NestJS y TypeScript.', 'I build backend features with NestJS and TypeScript.'),
    ('Desarrollé los flujos de facturación para empresas e integré la pasarela de pagos.', 'I built the company billing flows and integrated the payment gateway.'),
    ('Doy soporte a la arquitectura de datos y documento el sistema con diagramas de arquitectura.', 'I support the data architecture and document the system with architecture diagrams.'),
    ('Diagnostico y corrijo incidencias, con QA de cada cambio.', 'I diagnose and fix incidents, with QA on every change.'),
    ('CTO y cofundador', 'CTO and co-founder'),
    ('Lidero el producto y la arquitectura técnica de un SaaS clínico modular para profesionales de salud mental: pacientes, sesiones, agenda, cobranzas e informes.',
     'I lead product and technical architecture for a modular clinical SaaS for mental health professionals: patients, sessions, scheduling, billing and reports.'),
    ('Defino la visión de producto y las decisiones técnicas de principio a fin.', 'I own the product vision and the technical decisions end to end.'),
    ('Desarrollo full stack con React, Next.js y TypeScript, y diseño la arquitectura de datos y las integraciones.',
     'I build full stack with React, Next.js and TypeScript, and design the data architecture and integrations.'),
    (', con React, Vite y TypeScript, publicada en Vercel.', ', with React, Vite and TypeScript, deployed on Vercel.'),
    ('Arquitectura, pruebas y stack', 'Architecture, testing and stack'),
    ('Tres áreas de la ingeniería de software que trabajo a diario, y las herramientas que uso en cada capa.',
     'Three areas of software engineering I work on every day, and the tools I use in each layer.'),
    ('Diseño la arquitectura de datos e integraciones de Psicogni y documento la arquitectura en Wellnet con diagramas. Uso un método de arquitectura con IA: diseño por incrementos, contraste de decisiones y verificación de entregas.',
     "I design Psicogni's data architecture and integrations and document Wellnet's architecture with diagrams. I use an AI-assisted architecture method: incremental design, decision review and verified deliverables."),
    ('<h3>Pruebas y verificación</h3>', '<h3>Testing and verification</h3>'),
    ('Pruebas de API, web y rendimiento con Karate, Schemathesis y Cypress, en CI/CD con GitHub Actions y con trazabilidad de cada caso.',
     'API, web and performance testing with Karate, Schemathesis and Cypress, in CI/CD with GitHub Actions and traceability for every case.'),
    ('<h3>Gestión de software</h3>', '<h3>Software management</h3>'),
    ('Trabajo con Scrum y con roadmap: en Tutorly.AI para Fe y Alegría y en Psicogni, desde la priorización hasta el deploy.',
     'I work with Scrum and roadmaps: at Tutorly.AI for Fe y Alegría and at Psicogni, from prioritization to deploy.'),
    ('<h3>Interfaz</h3>', '<h3>Interface</h3>'),
    ('<h3>Servicios y APIs</h3>', '<h3>Services and APIs</h3>'),
    ('<h3>Datos</h3>', '<h3>Data</h3>'),
    ('<h3>Pruebas y calidad</h3>', '<h3>Testing and quality</h3>'),
    ('<h3>Nube y despliegue</h3>', '<h3>Cloud and deployment</h3>'),
    ('aria-label="Mi método de trabajo"', 'aria-label="How I work"'),
    ('<li>Entiendo el problema</li>', '<li>Understand the problem</li>'),
    ('<li>Defino el alcance</li>', '<li>Define the scope</li>'),
    ('<li>Modelo los datos</li>', '<li>Model the data</li>'),
    ('<li>Construyo</li>', '<li>Build</li>'),
    ('<li>Valido</li>', '<li>Validate</li>'),
    ('<li>Itero</li>', '<li>Iterate</li>'),
    ('<h2>Proyectos</h2>', '<h2>Projects</h2>'),
    ('Del pedido en una mesa a las pruebas de una billetera digital.', 'From ordering at a restaurant to testing a digital wallet.'),
    ('Compañero de salud a bordo para astronautas en una estación lunar o una base en Marte. Compara el ritmo cardiaco en reposo y la densidad ósea con la línea base de cada astronauta, y sigue funcionando cuando la comunicación con la Tierra se corta. Prototipo con datos simulados, para el reto de monitoreo de salud de NASA Space Apps Challenge 2026.',
     "An onboard health companion for astronauts on a lunar station or a Mars base. It compares resting heart rate and bone density with each astronaut's own baseline, and keeps working when contact with Earth drops. Prototype with simulated data, built for the NASA Space Apps Challenge 2026 health monitoring challenge."),
    ('Funciona sin conexión', 'Works offline'),
    ('<b>Contexto</b>', '<b>Context</b>'),
    ('<b>Caso</b>', '<b>Case study</b>'),
    ('<a href="/proyectos/psicogni/">Ver el caso de Psicogni</a>', '<a href="/en/projects/psicogni/">Read the Psicogni case</a>'),
    ('>Ver el caso</a>', '>Read the case</a>'),
    ('<b>Código</b>', '<b>Code</b>'),
    ('<b>Sitio</b>', '<b>Site</b>'),
    ('Qolqe Wallet · Pruebas automatizadas de API y web', 'Qolqe Wallet · Automated API and browser tests'),
    ('Verificación de una billetera digital: 187 escenarios de API y 65 escenarios web, pruebas de rendimiento y un pipeline de CI/CD con la matriz de trazabilidad. Trabajo en dupla con Franco.',
     'Verification of a digital wallet: 187 API scenarios and 65 web scenarios, performance tests and a CI/CD pipeline with a traceability matrix. Built as a pair with Franco.'),
    ('Pruebas y Verificación de Software, UTEC', 'Software Testing and Verification, UTEC'),
    ('Método de arquitectura con IA', 'AI-assisted architecture method'),
    ('Mi forma de resolver arquitectura de software con Claude y Codex: entender el escenario, diseñar por incrementos, contrastar decisiones y verificar las entregas, con contexto progresivo para que otro agente pueda continuar.',
     'How I solve software architecture with Claude and Codex: understand the scenario, design in increments, challenge decisions and verify deliverables, with progressive context so another agent can continue.'),
    ('Arquitectura de Software, UTEC', 'Software Architecture, UTEC'),
    ('Repositorio privado', 'Private repository'),
    ('Demostración de ingeniería de calidad: endpoints JSON con Django, pruebas con pytest, cobertura, análisis con SonarQube, PostgreSQL y Docker Compose.',
     'A quality engineering demo: JSON endpoints with Django, pytest tests, coverage, SonarQube analysis, PostgreSQL and Docker Compose.'),
    ('Calidad de software', 'Software quality'),
    ('Frontend de diagramas como código para la hackatón de Cloud Computing de UTEC, conectado a una API.',
     "Diagram-as-code frontend for UTEC's Cloud Computing hackathon, connected to an API."),
    ('Hackatón de Cloud Computing, UTEC', 'Cloud Computing hackathon, UTEC'),
    ('Plataforma educativa para Fe y Alegría, un cliente real. Desarrollé el frontend con React y Next.js, con vistas de alumno y docente, y lo integré con el backend usando Scrum.',
     'Learning platform for Fe y Alegría, a real client. I built the React and Next.js frontend, with student and teacher views, and integrated it with the backend using Scrum.'),
    ('Ingeniería de Software, UTEC 2025', 'Software Engineering, UTEC 2025'),
    ('Web de Jaramillo &amp; Asociados', 'Jaramillo &amp; Asociados website'),
    ('Web oficial de una firma legal de Huánuco, diseñada y desarrollada de punta a punta y publicada en Vercel.',
     'Official website for a law firm in Huánuco, Peru, designed and built end to end and deployed on Vercel.'),
    ('Cliente real, 2025', 'Real client, 2025'),
    ('Arquitectura de software', 'Software architecture'),
    ('<h2>Fuera del código</h2>', '<h2>Beyond code</h2>'),
    ('Hackatones, comunidad y emprendimiento.', 'Hackathons, community and entrepreneurship.'),
    ('Granit con la polera de NASA Space Apps Challenge 2026', 'Granit wearing the NASA Space Apps Challenge 2026 shirt'),
    ('Sede Lima. Mi equipo construyó ASTRAVITAL.', 'Lima venue. My team built ASTRAVITAL.'),
    ('Granit con su equipo en Disruption', 'Granit with his team at Disruption'),
    ('<small>Con mi equipo.</small>', '<small>With my team.</small>'),
    ('Seleccionado en la preincubadora de UTEC Ventures.', 'Selected for the UTEC Ventures pre-incubator.'),
    ('<h3>Banco de Alimentos Perú</h3>', '<h3>Banco de Alimentos Perú (food bank)</h3>'),
    ('Voluntario en rescate de alimentos desde enero de 2025, con más de 30 horas de servicio.',
     'Food rescue volunteer since January 2025, with more than 30 hours of service.'),
    ('<h2>Certificaciones</h2>', '<h2>Certifications</h2>'),
    ('Las más cercanas a mi trabajo. Hay 21 en total en mi LinkedIn.', 'The ones closest to my work. There are 21 in total on my LinkedIn.'),
    ('<h3>Python y Pandas</h3>', '<h3>Python and Pandas</h3>'),
    ('Ver las 21 certificaciones en LinkedIn', 'See all 21 certifications on LinkedIn'),
    ('<h2>Conversemos</h2>', "<h2>Let's talk</h2>"),
    ('Si construyes una startup o necesitas a alguien que piense la arquitectura y la calidad del software, escríbeme. Trabajo como independiente, en remoto, con equipos de cualquier país.',
     'If you are building a startup or need someone to own the architecture and quality of your software, email me. I work as an independent contractor, remotely, with teams in any country.'),
    ('Actualizado en diciembre de 2026. Los logos pertenecen a sus dueños.', 'Updated December 2026. Logos belong to their owners.'),
]

SERVICIOS = '''  <section class="hondo" id="servicios">
    <div class="marco">
      <h2>Work with me</h2>
      <p class="bajada">Remote engagements for startups and companies in the United States, Canada, Europe and the Gulf. I am based in Lima, Peru (UTC-5), so my workday overlaps US business hours.</p>
      <div class="dominios dos">
        <div class="dominio"><h3>Architecture review and design</h3><p>C4 diagrams, data models, integration plans and a written record of each decision, for a new system or the one you already run.</p></div>
        <div class="dominio"><h3>Backend and API development</h3><p>Node.js, NestJS and PostgreSQL services, billing and payment flows, and integrations with third-party APIs.</p></div>
        <div class="dominio"><h3>MVPs for startups</h3><p>From scope to deploy: a React or Next.js frontend, a typed backend and CI/CD, ready to show to users and investors.</p></div>
        <div class="dominio"><h3>Test automation and QA</h3><p>API, web and performance tests with Cypress, Karate and Schemathesis, wired into GitHub Actions.</p></div>
      </div>
      <div class="acciones">
        <a class="boton principal" href="mailto:granit.espinoza@utec.edu.pe?subject=Project%20inquiry">Email me about a project</a>
        <a class="boton" href="https://www.linkedin.com/in/granitespinoza/">Message me on LinkedIn</a>
        <a class="boton" href="/en/services/">View services</a>
      </div>
    </div>
  </section>

'''


def main():
    en = re.sub(r'  <section class="hondo" id="servicios">.*?</section>', SERVICIOS.rstrip(), ES, count=1, flags=re.S)
    faltan = [es for es, _ in PARES if es not in en]
    if faltan:
        print("FALTAN", len(faltan))
        for f in faltan:
            print("  ", f[:110])
        sys.exit(1)
    for es, ing in PARES:
        en = en.replace(es, ing)
    # rutas relativas desde /en/
    en = re.sub(r'(href|src)="(img|css|js|fonts)/', r'\1="../\2/', en)
    # hreflang
    # Los enlaces alternativos ya están incluidos en la portada original.
    # JSON-LD en inglés con ofertas de servicio
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', en, re.S)
    ld = json.loads(m.group(1))
    ld["inLanguage"] = "en"
    p = ld["mainEntity"]
    ld["url"] = BASE + "en/"
    p["knowsAbout"] = ["Software architecture", "Software engineering", "Software testing and verification", "Software project management",
                       "Backend development", "TypeScript", "Node.js", "NestJS", "Express", "React", "Next.js", "PostgreSQL", "Python",
                       "Cypress", "Docker", "AWS", "AI-assisted software development", "AI agents", "Multi-agent systems", "Startups"]
    p["award"] = ["Selected for Pre-IncUVa 2026, the UTEC Ventures pre-incubator"]
    p["makesOffer"] = [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "areaServed": ["US", "CA", "GB", "EU", "AE", "Worldwide"]}}
                       for n in ["Software architecture review and design", "Backend and API development", "MVP development for startups", "Test automation and QA"]]
    en = en[:m.start(1)] + "\n" + json.dumps(ld, ensure_ascii=False, indent=2) + "\n" + en[m.end(1):]
    # Mejoras de Dot (05-MEJORAS-PORTAFOLIO, 2026-12-09), revisadas por Claude
    for viejo, nuevo in [
        ('<a href="/proyectos/astravital/">Read the case</a>', '<a href="/en/projects/astravital/">Read the ASTRAVITAL case study</a>'),
        ('<a href="/proyectos/qolqe-wallet-qa/">Read the case</a>', '<a href="/en/projects/qolqe-wallet-qa/">Read the Qolqe Wallet QA case study</a>'),
    ]:
        assert viejo in en, viejo[:60]
        en = en.replace(viejo, nuevo, 1)
    (R / "en").mkdir(exist_ok=True)
    (R / "en" / "index.html").write_text(en, encoding="utf-8", newline="\n")

    # versión en español: hreflang y enlace a EN
    es = ES
    if 'hreflang="en"' not in es:
        es = es.replace(f'<link rel="canonical" href="{BASE}">', f'<link rel="canonical" href="{BASE}">\n' + ALTERNOS)
    (R / "index.html").write_text(es, encoding="utf-8", newline="\n")

    alt = "".join(f'    <xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>\n'
                  for h, u in [("es", BASE), ("en", BASE + "en/"), ("x-default", BASE + "en/")])
    def fecha(ruta):
        return datetime.date.fromtimestamp((R / ruta).stat().st_mtime).isoformat()
    urls = "".join(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{fecha(r)}</lastmod>\n{alt}  </url>\n"
                   for u, r in [(BASE, "index.html"), (BASE + "en/", "en/index.html")])
    urls += "".join(f"  <url>\n    <loc>{BASE}{r.replace("index.html", "")}</loc>\n    <lastmod>{fecha(r)}</lastmod>\n  </url>\n"
                    for r in ["cv/Granit_Espinoza_CV_EN.pdf", "cv/Granit_Espinoza_CV_ES.pdf",
                              "cv/Granit_Espinoza_CV_EN.html", "cv/Granit_Espinoza_CV_ES.html",
                              "proyectos/astravital/index.html", "proyectos/qolqe-wallet-qa/index.html",
                              "proyectos/psicogni/index.html", "en/services/index.html", "proyectos/agent-relay/index.html", "en/projects/agent-relay/index.html",
                              "en/projects/astravital/index.html", "en/projects/qolqe-wallet-qa/index.html", "en/projects/psicogni/index.html"])
    (R / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                                   'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n", encoding="utf-8", newline="\n")
    restos = [w for w in ["Experiencia", "Proyectos", "Conversemos", "Dónde", "Certificaciones", " y ", "Desarrollé"] if w in re.sub(r"<script.*?</script>", "", en, flags=re.S)]
    print("en/index.html", len(en), "restos en español:", restos)


main()
