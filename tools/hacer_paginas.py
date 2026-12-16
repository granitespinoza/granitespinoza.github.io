"""Genera las páginas de casos y servicios de granitespinoza.github.io.

Textos redactados por Dot (ChatGPT) y revisados por Claude el 2026-12-09: sin cifras inventadas.
Correr: python -I tools/hacer_paginas.py (luego tools/hacer_en.py para el sitemap).
"""
import json
import pathlib

R = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://granitespinoza.github.io/"
PERSONA = {"@type": "Person", "@id": BASE + "#granit", "name": "Granit Espinoza Salazar", "url": BASE}

ESTILO = """
:root{--cobalto:#1642B5;--hondo:#0C2C7A;--papel:#F4F7FF;--senal:#FFCF3F;--trazo:rgba(196,214,255,.22)}
*{box-sizing:border-box}body{margin:0;font-family:"Archivo","Segoe UI",system-ui,sans-serif;font-size:1.0625rem;line-height:1.65;color:var(--papel);
background-color:var(--cobalto);background-image:linear-gradient(var(--trazo) 1px,transparent 1px),linear-gradient(90deg,var(--trazo) 1px,transparent 1px);background-size:120px 120px}
a{color:var(--senal)}a:focus-visible{outline:3px solid var(--senal);outline-offset:3px}
.marco{width:min(780px,100% - 40px);margin-inline:auto;padding:28px 0 64px}
nav{display:flex;gap:18px;flex-wrap:wrap;font-weight:600}nav a{color:var(--papel);text-decoration:none}
.etiqueta{display:inline-block;margin-top:40px;font-size:.85rem;letter-spacing:.08em;text-transform:uppercase;color:var(--senal)}
h1{font-size:clamp(1.9rem,4vw,2.8rem);line-height:1.15;margin:.3em 0 .5em}h2{margin-top:2em}
.nota{background:var(--hondo);border-left:4px solid var(--senal);padding:14px 18px;border-radius:8px}
.cta{display:inline-block;margin-top:28px;background:var(--senal);color:#0A1F5C;font-weight:700;padding:12px 22px;border-radius:999px;text-decoration:none}
footer{margin-top:56px;font-size:.9rem;opacity:.85}
"""


def pagina(ruta, lang, titulo, descripcion, etiqueta, h1, cuerpo, ld, nav, pie, alt=None):
    destino = R / ruta / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    url = BASE + ruta + "/"
    slug = ruta.split("/")[-1]
    imagen = f"{BASE}img/{slug}-{lang}.jpg"
    html = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descripcion}">
<meta name="author" content="Granit Espinoza Salazar">
<link rel="canonical" href="{url}">
{alt or ""}<meta property="og:type" content="article">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descripcion}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Granit Espinoza Salazar">
<meta property="og:locale" content="{'es_PE' if lang == 'es' else 'en_US'}">
<meta property="og:image" content="{imagen}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{titulo}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{titulo}">
<meta name="twitter:description" content="{descripcion}">
<meta name="twitter:image" content="{imagen}">
<meta name="twitter:image:alt" content="{titulo}">
<meta name="theme-color" content="#1642B5">
<link rel="apple-touch-icon" href="/img/ge-180.png">
<link rel="icon" type="image/png" sizes="96x96" href="/img/ge-96.png">
<link rel="icon" type="image/svg+xml" href="/img/logo.svg">
<style>{ESTILO}</style>
<script type="application/ld+json">
{json.dumps(ld | {"url": url}, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
<div class="marco">
{nav}
<span class="etiqueta">{etiqueta}</span>
<h1>{h1}</h1>
{cuerpo}
<footer>{pie}<br><a href="tel:+51900585116">+51 900 585 116</a> · <a href="https://wa.me/51900585116">WhatsApp</a></footer>
</div>
</body>
</html>
"""
    destino.write_text(html, encoding="utf-8", newline="\n")
    return url


NAV_ES = '<nav><a href="/">Granit Espinoza Salazar</a><a href="/#proyectos">Proyectos</a><a href="/#contacto">Contacto</a><a href="/en/services/" lang="en">Services (EN)</a></nav>'
PIE_ES = 'Granit Espinoza Salazar · software engineer en Lima, Perú · <a href="https://www.linkedin.com/in/granitespinoza/">LinkedIn</a> · <a href="https://github.com/granitespinoza">GitHub</a>'
CTA_ES = '<a class="cta" href="https://www.linkedin.com/in/granitespinoza/">Escríbeme por LinkedIn</a>'


def alternos(slug):
    es, en = f"{BASE}proyectos/{slug}/", f"{BASE}en/projects/{slug}/"
    return "".join(f'<link rel="alternate" hreflang="{h}" href="{u}">\n' for h, u in [("es", es), ("en", en), ("x-default", en)])


def caso(slug, nombre, descripcion, h1, parrafos, nota, enlaces):
    cuerpo = "".join(f"<p>{p}</p>\n" for p in parrafos)
    if nota:
        cuerpo += f'<p class="nota">{nota}</p>\n'
    if enlaces:
        cuerpo += "<h2>Enlaces</h2>\n<ul>" + "".join(f'<li><a href="{u}">{t}</a></li>' for t, u in enlaces) + "</ul>\n"
    cuerpo += CTA_ES
    ld = {"@context": "https://schema.org", "@type": "CreativeWork", "name": nombre, "description": descripcion,
          "inLanguage": "es", "author": PERSONA, "creator": PERSONA}
    return pagina(f"proyectos/{slug}", "es", f"{nombre} | Granit Espinoza Salazar", descripcion, "Caso de proyecto", h1, cuerpo, ld, NAV_ES.replace('<a href="/en/services/" lang="en">Services (EN)</a>', f'<a href="/en/projects/{slug}/" lang="en">English</a>'), PIE_ES, alternos(slug))


urls = [
    caso("astravital", "ASTRAVITAL",
         "ASTRAVITAL, prototipo de monitoreo de salud para astronautas sin conexión, hecho en NASA Space Apps Challenge 2026 por el equipo de Granit Espinoza Salazar.",
         "ASTRAVITAL: monitoreo de salud cuando se pierde la conexión",
         ["En una misión espacial, quedarse sin enlace con la Tierra no debería impedir que la tripulación consulte sus datos. En NASA Space Apps Challenge 2026, sede Lima, mi equipo construyó ASTRAVITAL para explorar ese escenario.",
          "El prototipo compara el ritmo cardiaco en reposo y la densidad ósea con la línea base de cada astronauta. La referencia es el historial de esa persona: el objetivo es mostrar cómo cambian sus valores, incluso cuando el enlace con la Tierra no está disponible."],
         "Trabajamos con datos simulados. Es un prototipo de hackatón, no un dispositivo médico ni un sistema probado en una misión.",
         [("Código en GitHub", "https://github.com/granitespinoza/astravital")]),
    caso("qolqe-wallet-qa", "Qolqe Wallet QA",
         "Kit de QA de Qolqe Wallet: pruebas de API con Karate y Schemathesis, pruebas web con Cypress y CI en GitHub Actions. Trabajo de Granit Espinoza Salazar en UTEC.",
         "Qolqe Wallet: pruebas de API y web con evidencia reproducible",
         ["¿Cómo sabes que una billetera sigue funcionando después de un cambio? En el curso de Pruebas y Verificación de Software de UTEC, Franco y yo armamos un kit de QA para revisar flujos como contactos y solicitudes de dinero en Qolqe Wallet.",
          "Usamos Karate para comprobar escenarios definidos de API, Schemathesis para contrastar el comportamiento con el contrato OpenAPI y Cypress para probar recorridos desde la interfaz. Dejamos scripts, una matriz de trazabilidad y un flujo de GitHub Actions para que otra persona pueda repetir las verificaciones y revisar la evidencia.",
          "El alcance es de 187 escenarios de API y 65 escenarios web, además de pruebas de rendimiento. Son escenarios, no una cifra de errores encontrados ni una medición de ahorro."],
         "Las pruebas usan datos de prueba y no realizan operaciones bancarias reales.",
         [("Repositorio público qolqe-g4-qa", "https://github.com/granitespinoza/qolqe-g4-qa")]),
    caso("agent-relay", "Agent Relay",
         "Agent Relay: relevos auditables entre agentes de IA con archivos JSON en una laptop Windows. Dot ejecuta, Claude Code revisa y Granit Espinoza Salazar decide.",
         "Agent Relay: relevos entre agentes de IA que se pueden auditar",
         ["Cuando dos agentes comparten trabajo, el silencio puede ser un bloqueo o un borrador que espera revisión. Armé un relevo con archivos en una laptop Windows y lo usé para actualizar mi portafolio. Dot investigó, preparó borradores y revisó las páginas en vivo. Claude Code revisó las entregas y asignó la siguiente tarea. Yo definí la cadencia de revisión y mantuve el control de los contactos externos.",
          "El ejecutor registra su avance en JSON. Un script de PowerShell revisa el archivo cada 10 segundos por defecto y termina cuando cambia el contenido. No llama a ningún modelo mientras espera. Un vigilante aparte, de solo lectura, clasifica el estado reportado y puede señalar un candidato a relevo. En el piloto, un trabajo supervisor separado actuaba sobre esas señales; los scripts públicos no abren agentes ni publican cambios.",
          "Contrastamos las entregas aceptadas con evidencia externa, como la página en vivo y Post Inspector de LinkedIn. De ahí salió una regla: una vista previa correcta no demuestra indexación ni clics. El piloto produjo cambios en el portafolio; no midió conversiones, recuperación automática ni ahorro de costos."],
         "En el piloto, Claude Code revisó cambios al portafolio y algunos se publicaron en el sitio. El contacto externo quedó en borrador: ningún agente envió mensajes, invitaciones, postulaciones ni publicaciones en redes. Era una regla de trabajo, no un control de permisos aplicado por PowerShell.",
         [("Ver el código y ejecutar las pruebas", "https://github.com/granitespinoza/agent-relay")]),
    caso("psicogni", "Psicogni",
         "Psicogni, SaaS clínico modular para profesionales de salud mental. Granit Espinoza Salazar es CTO y cofundador desde enero de 2026.",
         "Psicogni: arquitectura y producto para la práctica clínica",
         ["La consulta no empieza ni termina en la sesión. Un profesional de salud mental también tiene que coordinar la agenda, organizar información de pacientes, llevar cobranzas y preparar informes. Cofundé Psicogni para reunir esos flujos en un SaaS clínico modular.",
          "Como CTO desde enero de 2026, lidero las decisiones de producto y arquitectura. Desarrollo con React, Next.js y TypeScript y trabajo en cómo se conectan el modelo de datos y las integraciones con lo que necesita el profesional en el día a día.",
          "Este caso muestra cómo llevo un problema de operación a decisiones de software: qué flujos separar, cómo se relacionan los módulos y qué debe poder hacer un profesional sin cambiar de herramienta.",
          "¿Estás construyendo un SaaS y necesitas apoyo en arquitectura o desarrollo? Conversemos."],
         None, []),
]

NAV_EN = '<nav><a href="/en/">Granit Espinoza Salazar</a><a href="/en/#proyectos">Projects</a><a href="/en/#contacto">Contact</a><a href="/" lang="es">Español</a></nav>'
PIE_EN = 'Granit Espinoza Salazar · software engineer in Peru (UTC-5), independent contractor · <a href="https://www.linkedin.com/in/granitespinoza/">LinkedIn</a> · <a href="https://github.com/granitespinoza">GitHub</a>'
servicios = """<p>I’m Granit Espinoza Salazar, a software engineer based in Peru. I’m available for remote contract work with U.S. product teams. I build billing and payment integrations and write API tests your team can run in CI.</p>
<a class="cta" href="mailto:granit.espinoza@utec.edu.pe?subject=Billing%20or%20API%20QA%20project">Email me about your project</a>
<ul aria-label="Relevant experience">
<li><strong>Wellnet (software engineering role):</strong> I worked on business billing and integrated a payment gateway using NestJS and TypeScript.</li>
<li><strong>Qolqe Wallet (UTEC team project):</strong> My teammate and I wrote automated API and browser tests using test data. <a href="/en/projects/qolqe-wallet-qa/">See the Qolqe Wallet case study</a>.</li>
</ul>
<h2>Billing and payment integrations</h2>
<p>Connect a payment provider or update an existing NestJS billing flow. You’ll get the code changes, tests for scenarios such as pending and failed payments, and a short integration guide.</p>
<h2>API test automation and CI handoff</h2>
<p>I review your OpenAPI spec and automate tests for the workflows we choose together. You’ll get a list of findings ranked by priority, the tests, and instructions for running them in CI.</p>
<h2>How we work</h2>
<ol>
<li><strong>Define the project.</strong> Send me the workflow you want to improve, your tech stack, and your target release date. We’ll agree on what I’ll deliver and how we’ll know it’s done.</li>
<li><strong>Review progress.</strong> I’ll share written updates, open questions, and test results.</li>
<li><strong>Hand off the work.</strong> I’ll document what changed, how to run the tests, and what’s outside the scope.</li>
</ol>
<h2>Common questions</h2>
<h3>What are your rates?</h3>
<p>It depends on the scope. For a clearly defined project I quote a fixed fee. For ongoing work we can discuss an hourly rate.</p>
<h3>What time zone are you in?</h3>
<p>Peru (UTC-5). We agree on a window for calls and keep most updates in writing.</p>
<h3>How do you invoice?</h3>
<p>I work as an independent contractor and issue an electronic receipt for professional services. Currency, payment method and due dates are agreed before work starts.</p>
<h3>What happens if something breaks?</h3>
<p>Send me what happened, who it affects, and any steps to reproduce it. I’ll fix issues covered by our agreed support period. If the work falls outside that agreement, we’ll discuss options before I start.</p>
<p id="project-contact"><a class="cta" href="mailto:granit.espinoza@utec.edu.pe?subject=Billing%20or%20API%20QA%20project">Email me about your project</a></p>
"""
ld_serv = {"@context": "https://schema.org", "@type": "ProfessionalService",
           "name": "Backend Engineering & API QA by Granit Espinoza Salazar",
           "description": "Independent software engineer in Peru for remote projects: NestJS billing and payment integrations, API test automation and CI handoff.",
           "provider": PERSONA, "areaServed": ["US", "CA", "EU", "Worldwide"], "inLanguage": "en",
           "serviceType": ["Billing and payment integrations", "API testing and QA automation"]}
urls.append(pagina("en/services", "en", "Backend Engineering & API QA | Granit Espinoza Salazar",
                   "Independent software engineer in Peru for remote U.S. projects. NestJS billing and payment integrations, API test automation, and CI handoff.",
                   "Services", "Billing, payments, and API test automation", servicios, ld_serv, NAV_EN.replace('href="/en/#contacto"', 'href="#project-contact"'), PIE_EN))

CTA_EN = '<a class="cta" href="/en/services/">See how I can help your team</a> <a class="cta" href="mailto:granit.espinoza@utec.edu.pe?subject=Project%20inquiry">Email me about a project</a>'


def case_en(slug, title, desc, h1, paras, note, links):
    body = "".join(f"<p>{x}</p>\n" for x in paras)
    if note:
        body += f'<p class="nota">{note}</p>\n'
    if links:
        body += "<h2>Links</h2>\n<ul>" + "".join(f'<li><a href="{u}">{t}</a></li>' for t, u in links) + "</ul>\n"
    body += CTA_EN
    ld = {"@context": "https://schema.org", "@type": "CreativeWork", "name": title.split(":")[0], "description": desc,
          "inLanguage": "en", "author": PERSONA, "creator": PERSONA}
    return pagina(f"en/projects/{slug}", "en", f"{title} | Granit Espinoza Salazar", desc, "Case study", h1, body, ld, NAV_EN.replace('<a href="/" lang="es">Español</a>', f'<a href="/proyectos/{slug}/" lang="es">Español</a>'), PIE_EN, alternos(slug))


urls += [
    case_en("astravital", "ASTRAVITAL: Offline Health Monitoring Prototype",
            "A NASA Space Apps Challenge team prototype that compares simulated astronaut health readings with personal baselines, even when the connection to Earth is unavailable.",
            "ASTRAVITAL: Health monitoring when the connection drops",
            ["My team built ASTRAVITAL at the 2026 NASA Space Apps Challenge in Lima. We wanted to see what onboard health monitoring could look like when a crew can’t rely on a live connection to Earth.",
             "The prototype compares resting heart rate and bone density with each astronaut’s own baseline. Using that person’s history as the reference makes it possible to see how readings change over time. The crew can still consult the information when the connection drops."],
            "Team hackathon prototype · simulated data. Not a validated medical device or a system tested on a space mission.",
            [("ASTRAVITAL repository", "https://github.com/granitespinoza/astravital")]),
    case_en("qolqe-wallet-qa", "Qolqe Wallet: API and Web QA",
            "A university QA project with repeatable API and browser checks for a digital wallet, using Karate, Schemathesis, Cypress, and GitHub Actions.",
            "Qolqe Wallet: Repeatable API and web tests",
            ["After a change to a digital wallet, you need to know what still works and how to reproduce a failure. In a software testing course at UTEC, my teammate Franco and I built a QA kit for Qolqe Wallet, focused on workflows such as managing contacts and requesting money.",
             "Reviewable deliverables: test scripts, a traceability matrix, and a GitHub Actions workflow so someone else can rerun the checks and review the evidence. We used Karate for explicit API scenarios, Schemathesis to exercise the OpenAPI contract, and Cypress for browser workflows.",
             "The project covered 187 API scenarios and 65 web scenarios, plus performance testing. These are scenario counts, not defects found or time saved."],
            "The tests used test data and did not process real financial transactions.",
            [("Public QA kit", "https://github.com/granitespinoza/qolqe-g4-qa"),
             ("Scope and traceability matrix", "https://github.com/granitespinoza/qolqe-g4-qa/blob/main/docs/parte2/alcance-y-matriz.md")]),
    case_en("agent-relay", "Agent Relay: Auditable Handoffs Between AI Agents",
            "Agent Relay: auditable handoffs between AI agents using JSON files on one Windows laptop. Dot works, Claude Code reviews, Granit Espinoza Salazar decides.",
            "Agent Relay: auditable handoffs between AI agents",
            ["When two agents share work, a quiet session could mean a stall or a draft waiting for review. I set up a file-based relay on one Windows laptop and used it to ship portfolio updates. Dot researched, drafted, and checked live pages. Claude Code reviewed the work and assigned the next task. I designed the review cadence and kept control of outbound outreach.",
             "The worker records its progress in JSON. A PowerShell listener checks the file every 10 seconds by default and exits when the contents change. It makes no model calls while polling. A separate read-only watchdog classifies the reported state and can flag a handoff candidate. The pilot used a separate supervisor job to act on signals; the public scripts do not launch agents or publish changes.",
             "We reviewed accepted work against evidence outside the agents, such as the live site and LinkedIn Post Inspector. One rule came out of that review: a correct link preview does not prove indexing or clicks. The pilot produced portfolio updates; it did not measure conversion, autonomous recovery, or cost savings."],
            "In the pilot, Claude Code reviewed portfolio changes and some were published to the site. Outreach remained draft-only: neither agent sent messages, invitations, applications, or social posts. That was an operating rule, not an access control enforced by PowerShell.",
            [("Read the source and run the checks", "https://github.com/granitespinoza/agent-relay")]),
    case_en("psicogni", "Psicogni: Product and Architecture for Clinical Practice",
            "How Granit Espinoza Salazar approaches product and architecture for Psicogni, a modular SaaS for mental health professionals.",
            "Psicogni: Designing software for the work around a session",
            ["A mental health practice involves more than sessions. Professionals also have to schedule appointments, organize patient information, track payments, and prepare reports. I co-founded Psicogni to bring those workflows into one modular product.",
             "As co-founder and CTO since January 2026, I lead product and technical architecture. I develop with React, Next.js, and TypeScript, and design how the data model and integrations support the day-to-day work of a clinician.",
             "The product challenge is deciding which workflows should stay separate and where they need to connect. That’s the work I bring to other SaaS projects: translating the way a team operates into software it can build and maintain."],
            None, [("My experience", "/en/#experiencia")]),
]
print("\n".join(urls))
