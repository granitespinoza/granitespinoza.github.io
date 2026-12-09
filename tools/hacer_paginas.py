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


def pagina(ruta, lang, titulo, descripcion, etiqueta, h1, cuerpo, ld, nav, pie):
    destino = R / ruta / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    url = BASE + ruta + "/"
    html = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descripcion}">
<meta name="author" content="Granit Espinoza Salazar">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descripcion}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}img/og.jpg">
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
<footer>{pie}</footer>
</div>
</body>
</html>
"""
    destino.write_text(html, encoding="utf-8", newline="\n")
    return url


NAV_ES = '<nav><a href="/">Granit Espinoza Salazar</a><a href="/#proyectos">Proyectos</a><a href="/#contacto">Contacto</a><a href="/en/services/" lang="en">Services (EN)</a></nav>'
PIE_ES = 'Granit Espinoza Salazar · software engineer en Lima, Perú · <a href="https://www.linkedin.com/in/granitespinoza/">LinkedIn</a> · <a href="https://github.com/granitespinoza">GitHub</a>'
CTA_ES = '<a class="cta" href="https://www.linkedin.com/in/granitespinoza/">Escríbeme por LinkedIn</a>'


def caso(slug, nombre, descripcion, h1, parrafos, nota, enlaces):
    cuerpo = "".join(f"<p>{p}</p>\n" for p in parrafos)
    if nota:
        cuerpo += f'<p class="nota">{nota}</p>\n'
    if enlaces:
        cuerpo += "<h2>Enlaces</h2>\n<ul>" + "".join(f'<li><a href="{u}">{t}</a></li>' for t, u in enlaces) + "</ul>\n"
    cuerpo += CTA_ES
    ld = {"@context": "https://schema.org", "@type": "CreativeWork", "name": nombre, "description": descripcion,
          "inLanguage": "es", "author": PERSONA, "creator": PERSONA}
    return pagina(f"proyectos/{slug}", "es", f"{nombre} | Granit Espinoza Salazar", descripcion, "Caso de proyecto", h1, cuerpo, ld, NAV_ES, PIE_ES)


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
servicios = """<p>I’m Granit Espinoza Salazar, a software engineer based in Peru. I work remotely with product teams as an independent contractor. I can help you ship a billing or payment integration and leave your team with tests it can run before the next release.</p>
<h2>Billing and payment integrations</h2>
<p>If you need to connect a payment provider or improve an existing billing workflow, I can map the flow, implement the backend changes, and test what happens when a payment is pending, fails, or needs to be retried. You get documented behavior, test cases for the agreed scenarios, and a handoff your team can maintain.</p>
<p>At Wellnet, I work with NestJS and TypeScript. My work there has included building business billing workflows and integrating a payment gateway. I don’t share private client code as a work sample.</p>
<h2>API testing and release confidence</h2>
<p>If your API changes faster than your test suite, I can review your OpenAPI contract, identify the workflows that matter most, and turn them into repeatable checks. I can hand over a prioritized findings list, an automated test suite for the agreed scope, and instructions to run it in CI.</p>
<p>In <a href="https://github.com/granitespinoza/qolqe-g4-qa">Qolqe Wallet QA</a>, a university project I built with a teammate, we used Karate and Schemathesis for API checks, Cypress for browser workflows, and GitHub Actions to run checks and preserve evidence. It uses test data, not live financial transactions.</p>
<h2>How we can work together</h2>
<p>I take on fixed-scope projects or ongoing remote contract work. We agree on the deliverables, acceptance criteria, and handoff before I start. I share written progress updates so your team can review changes without being in the same time zone.</p>
<p><b>Have a billing flow, payment integration, or API you need to ship with confidence?</b> Send me a note with your stack, the workflow you want to improve, and your target date.</p>
<a class="cta" href="https://www.linkedin.com/in/granitespinoza/">Message me on LinkedIn</a>
"""
ld_serv = {"@context": "https://schema.org", "@type": "ProfessionalService",
           "name": "Backend Engineering & API QA by Granit Espinoza Salazar",
           "description": "Independent software engineer in Peru for remote projects: NestJS billing and payment integrations, API test automation and CI handoff.",
           "provider": PERSONA, "areaServed": ["US", "CA", "EU", "Worldwide"], "inLanguage": "en",
           "serviceType": ["Billing and payment integrations", "API testing and QA automation"]}
urls.append(pagina("en/services", "en", "Backend Engineering & API QA | Granit Espinoza Salazar",
                   "Independent software engineer in Peru for remote U.S. projects. NestJS billing and payment integrations, API test automation, and CI handoff.",
                   "Services", "Backend engineering and API QA for U.S. product teams", servicios, ld_serv, NAV_EN, PIE_EN))
print("\n".join(urls))
