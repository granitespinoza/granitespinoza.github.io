"""Genera el CV de una página en inglés (Letter) y en español (A4), en HTML y PDF.

Uso, desde la raíz del sitio:
  python cv/hacer_cv.py                                      versión pública, sin teléfono, en cv/
  python cv/hacer_cv.py --telefono "+51 ..." --salida DIR    versión para postular, con teléfono, en DIR

El teléfono nunca se escribe en este archivo: el repositorio es público.
Formato pensado para ATS y lectores con IA: una columna, fuente Segoe UI con mapa Unicode (sin fuentes
Type3), encabezados estándar, y título, empresa y fechas en la misma línea de texto.
Prueba de lectura: extraer el texto con pdfminer, pypdf y pdfium y revisar campos (ver ESTADO del sitio).
Los datos salen de index.html y en/index.html; si cambian allí, cámbialos aquí.
"""
import argparse
import html
import pathlib
import subprocess

R = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

CSS = """
@page { size: %(pagina)s; margin: 0.36in 0.5in; }
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Segoe UI', Arial, sans-serif; font-size: 8.8pt; line-height: 1.2; color: #111827; }
a { color: #1642b5; text-decoration: none; }
header { border-bottom: 2px solid #1642b5; padding-bottom: 5pt; margin-bottom: 3pt; }
h1 { font-weight: 700; font-size: 21pt; line-height: 1.05; margin: 0; color: #0a1f5c; }
.titulo { font-size: 10.5pt; font-weight: 600; margin: 2pt 0 0; color: #1642b5; }
.contacto { font-size: 8.8pt; margin: 3pt 0 0; color: #374151; }
h2 { font-weight: 700; font-size: 9.6pt; letter-spacing: 0.06em; text-transform: uppercase;
     color: #1642b5; margin: 6pt 0 2.5pt; padding-bottom: 1.5pt; border-bottom: 1px solid #c9d7ff; }
p { margin: 0 0 2.5pt; }
.puesto { margin-bottom: 3.5pt; break-inside: avoid; }
.cab { margin: 0; }
.cab b { font-weight: 700; }
.cab .org { font-weight: 600; }
.sep { margin-left: 2.2pt; padding-left: 2.2pt; border-left: 0.5pt solid #6b7280; }
.fecha { color: #374151; }
.nota { color: #4b5563; font-style: italic; }
ul { margin: 1pt 0 0; padding: 0; list-style: none; }
li { margin: 0 0 1.2pt; padding-left: 10pt; text-indent: -7pt; }
li::before { content: "\\2022  "; }
.lista p { margin-bottom: 1.6pt; }
.lista b { font-weight: 700; }
"""


def esc(t):
    return html.escape(t, quote=False)


def cabecera(primero, *resto, clase="b"):
    """Una línea: el primer campo en negrita y cada campo siguiente tras un separador dibujado.

    El separador es un borde, no texto, y deja un hueco de 4,9 pt: más que el ancho típico de un
    carácter (unos 4,2 pt), así que los parsers por elementos (pdf.js, OpenResume) ven campos
    distintos, y menos que dos caracteres angostos (unos 5,8 pt), así que pdfminer los mantiene en
    la misma línea. Si cambian la fuente o el tamaño, vuelve a probar los dos.
    """
    inicio = f'<b>{esc(primero)}</b>' if clase == "b" else f'<span class="org">{esc(primero)}</span>'
    return f'<p class="cab">{inicio}' + ''.join(f'<span class="sep">{x}</span>' for x in resto) + '</p>'


def pagina_html(d, telefono=None):
    contacto = list(d["contacto"])
    if telefono:
        contacto.insert(1, (telefono, None))
    partes = [f'<!doctype html><html lang="{d["lang"]}"><head><meta charset="utf-8"><title>{esc(d["nombre"])}, {esc(d["doc"])}</title>',
              f'<meta name="author" content="{esc(d["nombre"])}"><style>{CSS % {"pagina": d["pagina"]}}</style></head><body>',
              f'<header><h1>{esc(d["nombre"])}</h1><p class="titulo">{esc(d["titulo"])}</p><p class="contacto">']
    partes.append(' | '.join(f'<a href="{url}">{esc(texto)}</a>' if url else esc(texto) for texto, url in contacto))
    partes.append('</p></header>')
    partes.append(f'<h2>{esc(d["h_resumen"])}</h2><p>{esc(d["resumen"])}</p>')
    partes.append(f'<h2>{esc(d["h_experiencia"])}</h2>')
    for p in d["experiencia"]:
        empresa = f'{p["empresa"]}, {p["lugar"]}'
        linea2 = cabecera(empresa, f'<span class="nota">{esc(p["nota"])}</span>', clase="org") if p.get("nota") else cabecera(empresa, clase="org")
        partes.append('<div class="puesto">' + cabecera(p["puesto"], f'<span class="fecha">{esc(p["fechas"])}</span>') + linea2)
        partes.append('<ul>' + ''.join(f'<li>{esc(x)}</li>' for x in p["logros"]) + '</ul></div>')
    partes.append(f'<h2>{esc(d["h_proyectos"])}</h2>')
    for p in d["proyectos"]:
        campos = [esc(p["contexto"])]
        if p.get("url"):
            campos.append(f'<a href="https://{p["url"]}">https://{esc(p["url"])}</a>')
        partes.append('<div class="puesto">' + cabecera(p["nombre"], *campos) + f'<p>{esc(p["texto"])}</p></div>')
    partes.append(f'<h2>{esc(d["h_habilidades"])}</h2><div class="lista">')
    partes += [f'<p><b>{esc(k)}:</b> {esc(v)}</p>' for k, v in d["habilidades"]]
    partes.append('</div>')
    escuela, lugar, fechas, titulo = d["educacion"]
    partes.append(f'<h2>{esc(d["h_educacion"])}</h2><div class="puesto">'
                  + cabecera(escuela, f'<span class="fecha">{esc(fechas)}</span>') + f'<p>{esc(titulo)}, {esc(lugar)}</p></div>')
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
    "titulo": "Full-Stack Software Engineer | TypeScript, Node.js, NestJS, PostgreSQL, React, Next.js",
    "contacto": [("Lima, Peru (UTC-5)", None), CONTACTO[0], ("https://granitespinoza.github.io/en", "https://granitespinoza.github.io/en/")] + CONTACTO[2:],
    "h_resumen": "Summary",
    "resumen": "Full-stack software engineer who builds backend features, billing and payment integrations, and automated API tests. Builds REST APIs "
               "with TypeScript, Node.js, NestJS, Express and PostgreSQL; React and Next.js frontends; Cypress tests and CI/CD with GitHub "
               "Actions; Docker and AWS. Software Engineer at Wellnet and CTO and Co-founder of Psicogni. Computer Science student at UTEC, "
               "specializing in Software Engineering. Based in Lima, Peru (UTC-5). Available for remote work as an "
               "independent contractor; we can agree on a window for calls.",
    "h_experiencia": "Experience",
    "experiencia": [
        {"puesto": "Full-Stack Software Engineer", "empresa": "Wellnet", "lugar": "Remote", "fechas": "Aug 2026 - Present",
         "nota": "B2B corporate wellness platform in Ecuador.",
         "logros": ["Build backend features and REST APIs with NestJS and TypeScript for a remote B2B corporate wellness platform.",
                    "Built the company billing flows and the payment gateway integration.",
                    "Support the data architecture and document the system with architecture diagrams.",
                    "Diagnose and resolve production incidents (production support), with QA on every change."]},
        {"puesto": "CTO and Co-founder", "empresa": "Psicogni", "lugar": "Lima, Peru", "fechas": "Jan 2026 - Present",
         "nota": "Modular clinical SaaS for mental health professionals.",
         "logros": ["Technical leadership: lead product and architecture for a modular clinical SaaS covering patients, sessions, scheduling, billing and reports.",
                    "Own the product vision and the technical decisions end to end.",
                    "Build full stack with React, Next.js and TypeScript, and design the data architecture and integrations."]},
        {"puesto": "Full-Stack Software Engineer", "empresa": "Glucky Health", "lugar": "Remote", "fechas": "Jun 2026 - Oct 2026",
         "nota": "Digital health for medical centers in Latin America.",
         "logros": ["Built the clinical records and patient follow-up module in a TypeScript monorepo with Node.js, Express, PostgreSQL and Drizzle ORM.",
                    "Integrated automations and WhatsApp messaging, and did the data modeling for business KPIs."]},
        {"puesto": "Freelance Web Developer", "empresa": "Jaramillo & Asociados (client project)", "lugar": "Huánuco, Peru", "fechas": "Dec 2025",
         "logros": ["Designed and built the law firm's website, alexjaramillo.info, with React, Vite and TypeScript, deployed on Vercel."]},
    ],
    "h_proyectos": "Projects",
    "proyectos": [
        {"nombre": "Qolqe Wallet QA", "contexto": "Software Testing and Verification, UTEC", "url": "github.com/granitespinoza/qolqe-g4-qa",
         "texto": "Built with a teammate: 187 API scenarios with Karate and Schemathesis, 65 browser scenarios with Cypress, performance tests and GitHub Actions CI with a traceability matrix. Test data only."},
        {"nombre": "ASTRAVITAL", "contexto": "NASA Space Apps Challenge 2026, Lima", "url": "github.com/granitespinoza/astravital",
         "texto": "Team prototype: offline health companion for astronauts that compares resting heart rate and bone density with each astronaut's own baseline. Simulated data."},
        {"nombre": "Tutorly.AI", "contexto": "Software Engineering course, UTEC, 2025",
         "texto": "React and Next.js frontend of a learning platform for Fe y Alegría, a real client, delivered with Scrum."},
    ],
    "h_habilidades": "Skills",
    "habilidades": [("Backend", "TypeScript, JavaScript, Node.js, NestJS, Express, Python, Django, REST APIs"),
                    ("Frontend", "React, Next.js, Vite, HTML, CSS"),
                    ("Data", "PostgreSQL, SQL, Drizzle ORM, Pandas, data modeling"),
                    ("Testing and CI/CD", "Test automation, Cypress, Karate, Schemathesis, pytest, SonarQube, GitHub Actions, API and performance testing"),
                    ("Cloud and tools", "Docker, AWS, Vercel, Huawei Cloud, Git, GitHub"),
                    ("Architecture and delivery", "Software architecture, C4 diagrams, architecture decision records, Scrum, code review"),
                    ("Languages", "Spanish (native), English (A2)")],
    "h_educacion": "Education",
    "educacion": ("University of Engineering and Technology (UTEC)", "Lima, Peru", "2023 - Dec 2027 (expected)",
                  "Computer Science, specializing in Software Engineering (undergraduate, in progress)"),
    "h_extra": "Certifications and Activities",
    "extra": [("Certifications (21 on LinkedIn)", "Cloud Advanced: Architecture and Technologies (Huawei, 2026), Ethical Hacker (Cisco, 2026), "
                                                  "Intro to Machine Learning (Kaggle, 2026), Foundations of Cybersecurity (Google, 2025)"),
              ("Startups and hackathons", "NASA Space Apps Challenge 2026, Lima. Selected for Pre-IncUVa 2026, the UTEC Ventures pre-incubator."),
              ("Volunteering", "Food rescue volunteer at Banco de Alimentos Perú since January 2025, 30+ hours of service.")],
}

ES = {
    "lang": "es", "pagina": "A4", "doc": "CV", "archivo": "Granit_Espinoza_CV_ES",
    "nombre": "Granit Espinoza Salazar",
    "titulo": "Desarrollador Full Stack (Software Engineer) | TypeScript, Node.js, NestJS, PostgreSQL, React",
    "contacto": [("Lima, Perú", None)] + CONTACTO,
    "h_resumen": "Perfil profesional",
    "resumen": "Desarrollador full stack para startups de SaaS y salud digital: APIs REST con TypeScript, Node.js, NestJS y PostgreSQL; "
               "frontend con React y Next.js; pruebas con Cypress y CI/CD con GitHub Actions; Git, Scrum, Docker y AWS. Software engineer en "
               "Wellnet y CTO y cofundador de Psicogni. Estudiante de Ciencia de la Computación en UTEC, con especialidad en Ingeniería de "
               "Software. Desde Lima, Perú (UTC-5); disponible para proyectos remotos como independiente, por recibo por honorarios.",
    "h_experiencia": "Experiencia",
    "experiencia": [
        {"puesto": "Desarrollador Full Stack (Software Engineer)", "empresa": "Wellnet", "lugar": "remoto", "fechas": "agosto 2026 - actualidad",
         "nota": "Plataforma B2B de bienestar corporativo en Ecuador.",
         "logros": ["Desarrollo funcionalidades de backend y APIs REST con NestJS y TypeScript.",
                    "Construí los flujos de facturación de la empresa e integré la pasarela de pagos.",
                    "Apoyo la arquitectura de datos y documento el sistema con diagramas de arquitectura.",
                    "Diagnostico y corrijo incidentes en producción, con QA en cada cambio."]},
        {"puesto": "CTO y cofundador", "empresa": "Psicogni", "lugar": "Lima", "fechas": "enero 2026 - actualidad",
         "nota": "SaaS clínico modular para profesionales de salud mental.",
         "logros": ["Lidero el producto y la arquitectura técnica: pacientes, sesiones, agenda, facturación y reportes.",
                    "Defino la visión de producto y las decisiones técnicas de principio a fin.",
                    "Desarrollo full stack con React, Next.js y TypeScript, y diseño la arquitectura de datos y las integraciones."]},
        {"puesto": "Desarrollador Full Stack (Software Engineer)", "empresa": "Glucky Health", "lugar": "remoto", "fechas": "junio 2026 - octubre 2026",
         "nota": "Salud digital para centros médicos de Latinoamérica.",
         "logros": ["Construí el módulo de historia clínica y seguimiento de pacientes en un monorepo TypeScript con Node.js, Express, PostgreSQL y Drizzle ORM.",
                    "Integré automatizaciones y mensajería por WhatsApp, y modelé la base de datos para los KPI del negocio."]},
        {"puesto": "Desarrollador web freelance", "empresa": "Jaramillo & Asociados (proyecto de cliente)", "lugar": "Huánuco", "fechas": "diciembre 2025",
         "logros": ["Diseñé y construí la web del estudio, alexjaramillo.info, con React, Vite y TypeScript, desplegada en Vercel."]},
    ],
    "h_proyectos": "Proyectos",
    "proyectos": [
        {"nombre": "ASTRAVITAL", "contexto": "NASA Space Apps Challenge 2026, Lima", "url": "github.com/granitespinoza/astravital",
         "texto": "Prototipo de equipo: compañero de salud sin conexión para astronautas que compara el ritmo cardiaco en reposo y la densidad ósea con la línea base de cada uno. Datos simulados."},
        {"nombre": "Qolqe Wallet QA", "contexto": "Pruebas y Verificación de Software, UTEC", "url": "github.com/granitespinoza/qolqe-g4-qa",
         "texto": "En dupla: 187 escenarios de API con Karate y Schemathesis, 65 web con Cypress, pruebas de rendimiento y CI en GitHub Actions con matriz de trazabilidad. Datos ficticios."},
        {"nombre": "Tutorly.AI", "contexto": "curso de Ingeniería de Software, UTEC, 2025",
         "texto": "Frontend en React y Next.js de una plataforma educativa para Fe y Alegría, cliente real, entregado con Scrum."},
    ],
    "h_habilidades": "Habilidades",
    "habilidades": [("Backend", "TypeScript, JavaScript, Node.js, NestJS, Express, Python, Django, APIs REST"),
                    ("Frontend", "React, Next.js, Vite, HTML, CSS"),
                    ("Datos", "PostgreSQL, SQL, Drizzle ORM, Pandas, modelado de datos"),
                    ("Pruebas y CI/CD", "Automatización de pruebas, Cypress, Karate, Schemathesis, pytest, SonarQube, GitHub Actions, pruebas de API y de rendimiento"),
                    ("Nube y herramientas", "Docker, AWS, Vercel, Huawei Cloud, Git, GitHub"),
                    ("Arquitectura y entrega", "Arquitectura de software, diagramas C4, registro de decisiones de arquitectura, Scrum, revisión de código"),
                    ("Idiomas", "Español (nativo), inglés (A2)")],
    "h_educacion": "Educación",
    "educacion": ("Universidad de Ingeniería y Tecnología (UTEC)", "Lima, Perú", "2023 - diciembre 2027 (previsto)",
                  "Ciencia de la Computación, especialidad en Ingeniería de Software (pregrado en curso)"),
    "h_extra": "Certificaciones y actividades",
    "extra": [("Certificaciones (21 en LinkedIn)", "Cloud Advanced: Architecture and Technologies (Huawei, 2026), Ethical Hacker (Cisco, 2026), "
                                                   "Intro to Machine Learning (Kaggle, 2026), Foundations of Cybersecurity (Google, 2025)"),
              ("Startups y hackathons", "NASA Space Apps Challenge 2026, Lima. Seleccionado en Pre-IncUVa 2026, la preincubadora de UTEC Ventures."),
              ("Voluntariado", "Rescate de alimentos en Banco de Alimentos Perú desde enero de 2025, más de 30 horas de servicio.")],
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--telefono", help="se agrega al contacto; solo para la versión de postulación")
    ap.add_argument("--salida", type=pathlib.Path, default=R, help="carpeta de salida (por defecto cv/)")
    args = ap.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    for datos in (EN, ES):
        h = args.salida / f'{datos["archivo"]}.html'
        h.write_text(pagina_html(datos, args.telefono), encoding="utf-8")
        pdf = args.salida / f'{datos["archivo"]}.pdf'
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
                        f"--print-to-pdf={pdf}", h.resolve().as_uri()], check=True, capture_output=True, timeout=120)
        print(pdf.name, pdf.stat().st_size, "bytes")
