"""Genera el CV de una página en inglés (Letter) y en español (A4), en HTML y PDF.

Uso, desde la raíz del sitio:  python cv/hacer_cv.py
Salidas: cv/Granit_Espinoza_CV_EN.pdf y cv/Granit_Espinoza_CV_ES.pdf (texto seleccionable, apto para ATS).
Los datos salen de index.html y en/index.html; si cambian allí, cámbialos aquí.
"""
import html
import pathlib
import subprocess

R = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

CSS = """
@font-face { font-family: Archivo; src: url('../fonts/archivo.woff2') format('woff2'); font-weight: 100 900; font-stretch: 62%% 125%%; }
@page { size: %(pagina)s; margin: 0.38in 0.48in; }
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Segoe UI', Arial, sans-serif; font-size: 8.8pt; line-height: 1.24; color: #111827; }
a { color: #1642b5; text-decoration: none; }
header { border-bottom: 2px solid #1642b5; padding-bottom: 6pt; margin-bottom: 4pt; }
h1 { font-family: Archivo, 'Segoe UI', sans-serif; font-weight: 800; font-stretch: 112%%; font-size: 23pt; line-height: 1.05; margin: 0; color: #0a1f5c; }
.titulo { font-size: 11pt; font-weight: 600; margin-top: 3pt; color: #1642b5; }
.contacto { font-size: 8.8pt; margin-top: 4pt; color: #374151; }
.contacto span + span::before { content: " | "; color: #9ca3af; }
h2 { font-family: Archivo, 'Segoe UI', sans-serif; font-weight: 750; font-size: 9.6pt; letter-spacing: 0.09em; text-transform: uppercase;
     color: #1642b5; margin: 7pt 0 3pt; padding-bottom: 1.5pt; border-bottom: 1px solid #c9d7ff; }
p { margin: 0 0 3pt; }
.puesto { margin-bottom: 4pt; break-inside: avoid; }
.fila { display: flex; justify-content: space-between; gap: 10pt; }
.fila b { font-weight: 700; }
.fecha { white-space: nowrap; color: #374151; }
.nota { color: #4b5563; font-style: italic; }
ul { margin: 1.5pt 0 0; padding-left: 13pt; }
li { margin: 0 0 1.2pt; }
.hab p { margin-bottom: 1.6pt; }
.hab b, .lista b { font-weight: 700; }
"""


def esc(t):
    return html.escape(t, quote=False)


def pagina_html(d):
    partes = [f'<!doctype html><html lang="{d["lang"]}"><head><meta charset="utf-8"><title>{esc(d["nombre"])}, {esc(d["doc"])}</title>',
              f'<meta name="author" content="{esc(d["nombre"])}"><style>{CSS % {"pagina": d["pagina"]}}</style></head><body>',
              f'<header><h1>{esc(d["nombre"])}</h1><div class="titulo">{esc(d["titulo"])}</div><div class="contacto">']
    for texto, url in d["contacto"]:
        partes.append(f'<span><a href="{url}">{esc(texto)}</a></span>' if url else f'<span>{esc(texto)}</span>')
    partes.append('</div></header>')
    partes.append(f'<h2>{esc(d["h_resumen"])}</h2><p>{esc(d["resumen"])}</p>')
    partes.append(f'<h2>{esc(d["h_experiencia"])}</h2>')
    for p in d["experiencia"]:
        partes.append(f'<div class="puesto"><div class="fila"><span><b>{esc(p["puesto"])}</b>, {esc(p["empresa"])}</span>'
                      f'<span class="fecha">{esc(p["fechas"])}</span></div>')
        if p.get("nota"):
            partes.append(f'<div class="nota">{esc(p["nota"])}</div>')
        partes.append('<ul>' + ''.join(f'<li>{esc(x)}</li>' for x in p["logros"]) + '</ul></div>')
    partes.append(f'<h2>{esc(d["h_proyectos"])}</h2>')
    for p in d["proyectos"]:
        enlace = f' | <a href="https://{p["url"]}">https://{esc(p["url"])}</a>' if p.get("url") else ''
        partes.append(f'<div class="puesto"><div><b>{esc(p["nombre"])}</b>, {esc(p["contexto"])}{enlace}</div><div>{esc(p["texto"])}</div></div>')
    partes.append(f'<h2>{esc(d["h_habilidades"])}</h2><div class="hab">')
    partes += [f'<p><b>{esc(k)}:</b> {esc(v)}</p>' for k, v in d["habilidades"]]
    partes.append('</div>')
    partes.append(f'<h2>{esc(d["h_educacion"])}</h2><div class="fila"><span><b>{esc(d["educacion"][0])}</b>, {esc(d["educacion"][1])}</span>'
                  f'<span class="fecha">{esc(d["educacion"][2])}</span></div>')
    partes.append(f'<h2>{esc(d["h_extra"])}</h2><div class="lista">')
    partes += [f'<p><b>{esc(k)}:</b> {esc(v)}</p>' for k, v in d["extra"]]
    partes.append('</div></body></html>')
    return ''.join(partes)


CONTACTO = [("granit.espinoza@utec.edu.pe", "mailto:granit.espinoza@utec.edu.pe"),
            ("https://granitespinoza.github.io", "https://granitespinoza.github.io/"),
            ("https://linkedin.com/in/granitespinoza", "https://www.linkedin.com/in/granitespinoza/"),
            ("https://github.com/granitespinoza", "https://github.com/granitespinoza")]

EN = {
    "lang": "en", "pagina": "letter", "doc": "Resume", "archivo": "Granit_Espinoza_CV_EN",
    "nombre": "Granit Espinoza Salazar",
    "titulo": "Full-Stack Software Engineer | TypeScript, Node.js, NestJS, PostgreSQL | React, Next.js | SaaS and Test Automation",
    "contacto": [("Lima, Peru (UTC-5)", None)] + CONTACTO,
    "h_resumen": "Summary",
    "resumen": "Full-stack software engineer with product-building experience across three startups in SaaS and HealthTech. Builds TypeScript "
               "backends with Node.js, NestJS, Express and PostgreSQL, React and Next.js frontends, and automated tests in GitHub Actions CI/CD. "
               "Software Engineer at Wellnet and CTO and Co-founder of Psicogni. Computer Science student at UTEC, specializing in Software "
               "Engineering. Based in Lima, Peru (UTC-5), with U.S. business-hours overlap.",
    "h_experiencia": "Experience",
    "experiencia": [
        {"puesto": "Software Engineer, Full Stack", "empresa": "Wellnet (remote)", "fechas": "Aug 2026 to Present",
         "nota": "B2B corporate wellness platform in Ecuador.",
         "logros": ["Build backend features and APIs with NestJS and TypeScript for a remote B2B corporate wellness platform.",
                    "Built the company billing flows and the payment gateway integration.",
                    "Support the data architecture and document the system with architecture diagrams.",
                    "Diagnose and resolve production incidents (production support), with QA on every change."]},
        {"puesto": "CTO and Co-founder", "empresa": "Psicogni, Lima", "fechas": "Jan 2026 to Present",
         "nota": "Modular clinical SaaS for mental health professionals.",
         "logros": ["Technical leadership: lead product and architecture for a modular clinical SaaS covering patients, sessions, scheduling, billing and reports.",
                    "Own the product vision and the technical decisions end to end.",
                    "Build full stack with React, Next.js and TypeScript, and design the data architecture and integrations."]},
        {"puesto": "Software Engineer, Full Stack", "empresa": "Glucky Health", "fechas": "Jun 2026 to Oct 2026",
         "nota": "Digital health for medical centers in Latin America.",
         "logros": ["Built the clinical records and patient follow-up module in a TypeScript monorepo with Node.js, Express, PostgreSQL and Drizzle ORM.",
                    "Integrated automations and WhatsApp messaging, and did the data modeling for business KPIs."]},
        {"puesto": "Web Developer, client project", "empresa": "Jaramillo & Asociados, Huánuco", "fechas": "Jan 2026 to Mar 2026",
         "logros": ["Designed and built the law firm's website, alexjaramillo.info, with React, Vite and TypeScript, deployed on Vercel."]},
    ],
    "h_proyectos": "Selected projects",
    "proyectos": [
        {"nombre": "Qolqe Wallet QA", "contexto": "Software Testing and Verification, UTEC", "url": "github.com/granitespinoza/qolqe-g4-qa",
         "texto": "Built 187 API and 65 web test scenarios with Karate and Schemathesis, plus performance tests, a GitHub Actions CI/CD pipeline and a traceability matrix."},
        {"nombre": "ASTRAVITAL", "contexto": "NASA Space Apps Challenge 2026, Lima", "url": "github.com/granitespinoza/astravital",
         "texto": "Offline health companion for astronauts that compares resting heart rate and bone density with each astronaut's own baseline."},
        {"nombre": "Tutorly.AI", "contexto": "Software Engineering, UTEC 2025",
         "texto": "React and Next.js frontend of a learning platform for Fe y Alegría, a real client, delivered with Scrum."},
    ],
    "h_habilidades": "Skills",
    "habilidades": [("Backend", "TypeScript, JavaScript, Node.js, NestJS, Express, Python, Django, API development"),
                    ("Frontend", "React, Next.js, Vite"),
                    ("Data", "PostgreSQL, Drizzle ORM, Pandas, data modeling"),
                    ("Testing and CI/CD", "Test automation, Cypress, Karate, Schemathesis, pytest, SonarQube, GitHub Actions, API and performance testing"),
                    ("Cloud and tools", "Docker, AWS, Vercel, Huawei Cloud, Git, GitHub"),
                    ("Architecture and delivery", "Software architecture, C4 diagrams, decision records, Scrum, code review")],
    "h_educacion": "Education",
    "educacion": ("Universidad de Ingeniería y Tecnología (UTEC), Lima, Peru", "Bachelor of Science in Computer Science, Software Engineering specialization", "Aug 2023 to Present"),
    "h_extra": "Certifications and activities",
    "extra": [("Certifications (21 on LinkedIn)", "Cloud Advanced: Architecture and Technologies (Huawei, 2026), Ethical Hacker (Cisco, 2026), "
                                                  "Intro to Machine Learning (Kaggle, 2026), Foundations of Cybersecurity (Google, 2025)"),
              ("Startups and hackathons", "NASA Space Apps Challenge 2026, Lima. Selected for Pre-IncUVa 2026, the UTEC Ventures pre-incubator."),
              ("Languages", "Spanish (native), English (A2)"),
              ("Volunteering", "Food rescue volunteer at Banco de Alimentos Perú since January 2025, 30+ hours of service.")],
}

ES = {
    "lang": "es", "pagina": "A4", "doc": "CV", "archivo": "Granit_Espinoza_CV_ES",
    "nombre": "Granit Espinoza Salazar",
    "titulo": "Ingeniero de software: arquitectura de software, backend y pruebas para startups",
    "contacto": [("Lima, Perú", None)] + CONTACTO,
    "h_resumen": "Perfil",
    "resumen": "Ingeniero de software que construye productos de principio a fin para startups: backend tipado con NestJS, TypeScript y "
               "PostgreSQL, frontend con React y Next.js, y pruebas automatizadas en CI/CD. Software engineer en Wellnet y CTO y "
               "cofundador de Psicogni. Estudiante de Ciencia de la Computación en UTEC, con especialidad en Ingeniería de Software.",
    "h_experiencia": "Experiencia",
    "experiencia": [
        {"puesto": "Software Engineer, full stack", "empresa": "Wellnet (remoto)", "fechas": "ago. 2026 a la fecha",
         "nota": "Plataforma B2B de bienestar corporativo en Ecuador.",
         "logros": ["Desarrollo funcionalidades de backend con NestJS y TypeScript.",
                    "Construí los flujos de facturación de la empresa e integré la pasarela de pagos.",
                    "Apoyo la arquitectura de datos y documento el sistema con diagramas de arquitectura.",
                    "Diagnostico y corrijo incidentes en producción, con QA en cada cambio."]},
        {"puesto": "CTO y cofundador", "empresa": "Psicogni, Lima", "fechas": "ene. 2026 a la fecha",
         "nota": "SaaS clínico modular para profesionales de salud mental.",
         "logros": ["Lidero el producto y la arquitectura técnica: pacientes, sesiones, agenda, facturación y reportes.",
                    "Defino la visión de producto y las decisiones técnicas de principio a fin.",
                    "Desarrollo full stack con React, Next.js y TypeScript, y diseño la arquitectura de datos y las integraciones."]},
        {"puesto": "Software Engineer, full stack", "empresa": "Glucky Health", "fechas": "jun. 2026 a oct. 2026",
         "nota": "Salud digital para centros médicos de Latinoamérica.",
         "logros": ["Construí el módulo de historia clínica y seguimiento de pacientes en un monorepo TypeScript con Node.js, Express, PostgreSQL y Drizzle ORM.",
                    "Integré automatizaciones y mensajería por WhatsApp, y modelé la base de datos para los KPI del negocio."]},
        {"puesto": "Desarrollador web, proyecto de cliente", "empresa": "Jaramillo & Asociados, Huánuco", "fechas": "ene. 2026 a mar. 2026",
         "logros": ["Diseñé y construí la web del estudio, alexjaramillo.info, con React, Vite y TypeScript, desplegada en Vercel."]},
    ],
    "h_proyectos": "Proyectos destacados",
    "proyectos": [
        {"nombre": "ASTRAVITAL", "contexto": "NASA Space Apps Challenge 2026, Lima", "url": "github.com/granitespinoza/astravital",
         "texto": "Compañero de salud sin conexión para astronautas: compara el ritmo cardiaco en reposo y la densidad ósea con la línea base de cada uno."},
        {"nombre": "Qolqe Wallet QA", "contexto": "Pruebas y Verificación de Software, UTEC", "url": "github.com/granitespinoza/qolqe-g4-qa",
         "texto": "187 escenarios de API y 65 web con Karate y Schemathesis, pruebas de rendimiento y un pipeline en GitHub Actions con matriz de trazabilidad."},
        {"nombre": "Tutorly.AI", "contexto": "Ingeniería de Software, UTEC 2025",
         "texto": "Frontend en React y Next.js de una plataforma educativa para Fe y Alegría, cliente real, entregado con Scrum."},
    ],
    "h_habilidades": "Habilidades",
    "habilidades": [("Lenguajes y frameworks", "TypeScript, JavaScript, Python, Node.js, NestJS, Express, React, Next.js, Django"),
                    ("Datos", "PostgreSQL, Drizzle ORM, Pandas"),
                    ("Pruebas y calidad", "Cypress, Karate, Schemathesis, pytest, SonarQube, GitHub Actions (CI/CD)"),
                    ("Nube y herramientas", "Docker, AWS, Vercel, Huawei Cloud, Git"),
                    ("Prácticas", "Arquitectura de software (diagramas C4, registro de decisiones), Scrum, revisión de código, QA en cada cambio")],
    "h_educacion": "Educación",
    "educacion": ("UTEC, Universidad de Ingeniería y Tecnología", "Ciencia de la Computación, especialidad en Ingeniería de Software, Lima", "ago. 2023 a la fecha"),
    "h_extra": "Certificaciones y actividades",
    "extra": [("Certificaciones (21 en LinkedIn)", "Cloud Advanced: Architecture and Technologies (Huawei, 2026), Ethical Hacker (Cisco, 2026), "
                                                   "Intro to Machine Learning (Kaggle, 2026), Foundations of Cybersecurity (Google, 2025)"),
              ("Startups y hackathons", "NASA Space Apps Challenge 2026, Lima. Seleccionado en Pre-IncUVa 2026, la preincubadora de UTEC Ventures."),
              ("Idiomas", "Español (nativo), inglés (A2)"),
              ("Voluntariado", "Rescate de alimentos en Banco de Alimentos Perú desde enero de 2025, más de 30 horas de servicio.")],
}

for datos in (EN, ES):
    h = R / f'{datos["archivo"]}.html'
    h.write_text(pagina_html(datos), encoding="utf-8")
    pdf = R / f'{datos["archivo"]}.pdf'
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
                    f"--print-to-pdf={pdf}", h.as_uri()], check=True, capture_output=True, timeout=120)
    print(pdf.name, pdf.stat().st_size, "bytes")
