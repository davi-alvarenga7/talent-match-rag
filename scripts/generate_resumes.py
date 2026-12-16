"""Gera 12 currículos fictícios em PDF para testes do TalentMatch AI.

Execução:
    python scripts/generate_resumes.py

Os PDFs são salvos em data/curriculos/ com nomes padronizados.
"""

import os
from fpdf import FPDF

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "curriculos")

# Currículos fictícios variados (nome, arquivo, conteudo em texto estruturado)
CURRICULOS = [
    {
        "nome": "Ana Silva",
        "arquivo": "01_ana_silva_backend.pdf",
        "conteudo": """
ANA SILVA
Desenvolvedora Backend Pleno
Email: ana.silva@email.com | Telefone: (11) 99999-1111 | LinkedIn: linkedin.com/in/ana-silva
Local: São Paulo, SP

RESUMO PROFISSIONAL
Desenvolvedora Backend com 4 anos de experiência na construção de APIs REST usando Python, Django e FastAPI.
Experiência sólida com bancos de dados PostgreSQL e MongoDB. Inglês avançado, leitura técnica fluente e
participação em equipes internacionais. Atuação em metodologias ágeis (Scrum/Kanban) e pipelines de CI/CD
com GitHub Actions e Docker.

EXPERIÊNCIA
Empresa Tech Solutions — Desenvolvedora Backend | 2021 – Presente
• Desenvolvimento de APIs RESTful em Python com FastAPI e Django REST Framework.
• Modelagem e otimização de bancos de dados PostgreSQL (consultas complexas, índices, particionamento).
• Integração com serviços externos e mensageria usando RabbitMQ e Redis.
• Implantação de aplicações em contêineres Docker e orquestração com Kubernetes.
• Participação em cerimônias ágeis (daily, planning, review, retrospectiva).

Startup Inovadora — Estagiária de Desenvolvimento | 2019 – 2021
• Suporte na manutenção de APIs legadas em Python/Flask.
• Criação de testes unitários com pytest e integração contínua com GitHub Actions.
• Documentação técnica de endpoints usando Swagger/OpenAPI.

EDUCAÇÃO
Universidade de São Paulo — Bacharelado em Ciência da Computação | 2019
Curso de Inglês Avançado — CCAA | 2018

HABILIDADES TÉCNICAS
• Linguagens: Python (avançado), SQL, JavaScript (básico)
• Frameworks: FastAPI, Django, Flask, Docker
• Bancos de dados: PostgreSQL, MongoDB, Redis
• Ferramentas: Git, GitHub Actions, Kubernetes, RabbitMQ
• Idiomas: Português (nativo), Inglês (avançado)

CERTIFICAÇÕES
• AWS Cloud Practitioner — 2022
""",
    },
    {
        "nome": "Bruno Costa",
        "arquivo": "02_bruno_costa_frontend.pdf",
        "conteudo": """
BRUNO COSTA
Desenvolvedor Frontend Sênior
Email: bruno.costa@email.com | Telefone: (11) 98888-2222 | LinkedIn: linkedin.com/in/bruno-costa
Local: Rio de Janeiro, RJ

RESUMO PROFISSIONAL
Desenvolvedor Frontend com 6 anos de experiência focado em React, TypeScript e Next.js.
Criação de interfaces responsivas, acessíveis e de alto desempenho. Experiência com estado global
(Redux, Zustand), testes (Jest, React Testing Library) e implantação em Vercel/Netlify.
Inglês intermediário, leitura de documentação técnica em inglês sem dificuldades.

EXPERIÊNCIA
Agência Digital Web — Desenvolvedor Frontend Sênior | 2020 – Presente
• Desenvolvimento de SPAs com React 18, TypeScript e Next.js (App Router).
• Gerenciamento de estado com Zustand e Redux Toolkit.
• Testes automatizados com Jest e React Testing Library (cobertura > 80%).
• Otimização de performance (Core Web Vitals, lazy loading, code splitting).
• Liderança técnica de squads de frontend (3 desenvolvedores).

E-commerce Startup — Desenvolvedor Frontend Pleno | 2018 – 2020
• Construção de componentes reutilizáveis com React e Styled Components.
• Integração com APIs REST e GraphQL (Apollo Client).
• Implementação de design system interno.

EDUCAÇÃO
Universidade Federal do Rio de Janeiro — Sistemas de Informação | 2018

HABILIDADES TÉCNICAS
• Linguagens: TypeScript (avançado), JavaScript (avançado), HTML5, CSS3
• Frameworks: React, Next.js, Tailwind CSS, Styled Components
• Estado: Zustand, Redux Toolkit, React Query
• Testes: Jest, React Testing Library, Cypress
• Ferramentas: Git, Vercel, Netlify, Figma
• Idiomas: Português (nativo), Inglês (intermediário)

CERTIFICAÇÕES
• Meta Front-End Developer — 2021
""",
    },
    {
        "nome": "Carla Mendes",
        "arquivo": "03_carla_mendes_data.pdf",
        "conteudo": """
CARLA MENDES
Cientista de Dados
Email: carla.mendes@email.com | Telefone: (11) 97777-3333 | LinkedIn: linkedin.com/in/carla-mendes
Local: Belo Horizonte, MG

RESUMO PROFISSIONAL
Cientista de Dados com 5 anos de experiência em modelagem preditiva, análise exploratória e
implantação de modelos de machine learning em produção. Experiência com Python, pandas, scikit-learn,
PySpark e bancos de dados SQL/NoSQL. Inglês fluente, certificação AWS Machine Learning Specialty.

EXPERIÊNCIA
Data Lab Corp — Cientista de Dados Pleno | 2021 – Presente
• Desenvolvimento de modelos de classificação e regressão com scikit-learn e XGBoost.
• Pipelines de dados com PySpark e Airflow (processamento de TB de dados mensais).
• Implantação de modelos como APIs REST usando FastAPI e Docker.
• Análise de experimentos A/B e medição de impacto de negócio.
• Inglês fluente em reuniões com stakeholders internacionais.

Fintech Alpha — Analista de Dados Júnior | 2019 – 2021
• Consultas SQL complexas em PostgreSQL e BigQuery.
• Dashboards executivos com Power BI e Looker.
• Limpeza e preparação de dados com pandas e NumPy.

EDUCAÇÃO
Universidade Federal de Minas Gerais — Estatística | 2019

HABILIDADES TÉCNICAS
• Linguagens: Python (avançado), SQL, R (básico)
• ML: scikit-learn, XGBoost, PyTorch, TensorFlow, PySpark
• Bancos de dados: PostgreSQL, BigQuery, MongoDB
• Ferramentas: Git, Airflow, Docker, AWS (SageMaker, Lambda), Power BI, Looker
• Idiomas: Português (nativo), Inglês (fluente)

CERTIFICAÇÕES
• AWS Machine Learning Specialty — 2022
• Google Data Analytics — 2020
""",
    },
    {
        "nome": "Daniel Oliveira",
        "arquivo": "04_daniel_oliveira_devops.pdf",
        "conteudo": """
DANIEL OLIVEIRA
Engenheiro DevOps / SRE
Email: daniel.oliveira@email.com | Telefone: (11) 96666-4444 | LinkedIn: linkedin.com/in/daniel-oliveira
Local: Curitiba, PR

RESUMO PROFISSIONAL
Engenheiro DevOps com 5 anos de experiência em infraestrutura como código, CI/CD, Kubernetes e
monitoramento. Experiência com AWS, Terraform, Docker, GitHub Actions, Prometheus e Grafana.
Automação de pipelines e redução de tempo de deploy. Inglês intermediário-avançado.

EXPERIÊNCIA
Cloud Systems — Engenheiro DevOps Pleno | 2020 – Presente
• Infraestrutura como código com Terraform e AWS CloudFormation.
• Orquestração de contêineres com Kubernetes (EKS) e Helm.
• Pipelines CI/CD com GitHub Actions, GitLab CI e Jenkins.
• Monitoramento e alertas com Prometheus, Grafana, ELK Stack.
• Otimização de custos de nuvem (FinOps) — redução de 30% na conta AWS.

Tech Infra — Suporte de Infraestrutura | 2018 – 2020
• Administração de servidores Linux (Ubuntu, CentOS).
• Backup e recuperação de desastres.
• Suporte a redes (TCP/IP, DNS, HTTP/S, VPN).

EDUCAÇÃO
Universidade Federal do Paraná — Engenharia da Computação | 2018

HABILIDADES TÉCNICAS
• Nuvem: AWS (EC2, EKS, S3, RDS, Lambda, IAM), Azure (básico)
• IaC: Terraform, CloudFormation, Ansible
• Contêineres: Docker, Kubernetes, Helm
• CI/CD: GitHub Actions, GitLab CI, Jenkins
• Monitoramento: Prometheus, Grafana, ELK, Datadog
• Linguagens: Python (intermediário), Bash, Go (básico)
• Idiomas: Português (nativo), Inglês (intermediário-avançado)

CERTIFICAÇÕES
• AWS Certified Solutions Architect — Associate — 2021
• CKA (Certified Kubernetes Administrator) — 2022
""",
    },
    {
        "nome": "Fernanda Lima",
        "arquivo": "05_fernanda_lima_qa.pdf",
        "conteudo": """
FERNANDA LIMA
Analista de QA Automação
Email: fernanda.lima@email.com | Telefone: (11) 95555-5555 | LinkedIn: linkedin.com/in/fernanda-lima
Local: Porto Alegre, RS

RESUMO PROFISSIONAL
Analista de QA com 4 anos de experiência focada em automação de testes funcionais, API e mobile.
Experiência com Cypress, Selenium, Playwright, Postman e Newman. Integração de testes em pipelines
CI/CD. Inglês intermediário, leitura de documentação técnica em inglês.

EXPERIÊNCIA
QualiTest — Analista de QA Pleno | 2021 – Presente
• Automação de testes E2E com Cypress e Playwright (cobertura > 85%).
• Testes de API REST com Postman e Newman (coleções automatizadas).
• Testes móveis com Appium (Android/iOS).
• Defeitos reportados e rastreados no Jira e Azure DevOps.
• Integração de testes automatizados no pipeline GitHub Actions.

Software House Beta — Estagiária de QA | 2019 – 2021
• Testes manuais funcionais e de regressão.
• Criação de casos de prova e planos de teste.
• Execução de testes de usabilidade.

EDUCAÇÃO
Faculdade Senac — Análise e Desenvolvimento de Sistemas | 2021

HABILIDADES TÉCNICAS
• Automação: Cypress, Playwright, Selenium, Appium
• API: Postman, Newman, RestAssured
• Gestão de defeitos: Jira, Azure DevOps, Trello
• CI/CD: GitHub Actions, GitLab CI
• Linguagens: JavaScript, TypeScript, Java (básico)
• Idiomas: Português (nativo), Inglês (intermediário)

CERTIFICAÇÕES
• ISTQB Foundation Level — 2020
""",
    },
    {
        "nome": "Gustavo Santos",
        "arquivo": "06_gustavo_santos_mobile.pdf",
        "conteudo": """
GUSTAVO SANTOS
Desenvolvedor Mobile
Email: gustavo.santos@email.com | Telefone: (11) 94444-6666 | LinkedIn: linkedin.com/in/gustavo-santos
Local: Florianópolis, SC

RESUMO PROFISSIONAL
Desenvolvedor Mobile com 4 anos de experiência em React Native e Flutter. Criação de aplicativos
iOS e Android com foco em desempenho, usabilidade e integração com APIs REST. Publicação na
App Store e Google Play. Inglês intermediário.

EXPERIÊNCIA
App Studio — Desenvolvedor Mobile Pleno | 2021 – Presente
• Desenvolvimento de apps iOS/Android com React Native e TypeScript.
• Integração com APIs REST e WebSocket (tempo real).
• Gerenciamento de estado com Redux e Zustand.
• Publicação e manutenção de apps na App Store e Google Play Store.
• Otimização de performance (tempo de inicialização, uso de memória).

Mobile Devs — Desenvolvedor Mobile Júnior | 2019 – 2021
• Desenvolvimento de módulos em Flutter (Dart).
• Consumo de APIs REST com Dio e Retrofit.
• Testes de interface com Detox.

EDUCAÇÃO
Universidade Federal de Santa Catarina — Sistemas para Internet | 2019

HABILIDADES TÉCNICAS
• Mobile: React Native, Flutter, Swift (básico), Kotlin (básico)
• Estado: Redux, Zustand, MobX
• Linguagens: TypeScript, JavaScript, Dart
• Ferramentas: Git, Xcode, Android Studio, Fastlane, Firebase
• Idiomas: Português (nativo), Inglês (intermediário)

CERTIFICAÇÕES
• Meta iOS Developer — 2022
""",
    },
    {
        "nome": "Helena Rocha",
        "arquivo": "07_helena_rocha_ux.pdf",
        "conteudo": """
HELENA ROCHA
UX/UI Designer
Email: helena.rocha@email.com | Telefone: (11) 93333-7777 | LinkedIn: linkedin.com/in/helena-rocha
Local: Salvador, BA

RESUMO PROFISSIONAL
UX/UI Designer com 5 anos de experiência em design de produtos digitais, pesquisa com usuários,
wireframes, prototipação e design systems. Experiência com Figma, Adobe XD, UsabilityHub e
testes de usabilidade. Colaboração constante com times de desenvolvimento (handoff).

EXPERIÊNCIA
Product Design Co — UX/UI Designer Sênior | 2020 – Presente
• Pesquisa qualitativa e quantitativa (entrevistas, questionários, testes de usabilidade).
• Criação de wireframes, prototipação de alta fidelidade e design systems no Figma.
• Handoff para desenvolvedores com especificações detalhadas e componentes reutilizáveis.
• Acessibilidade (WCAG 2.1) e design responsivo.
• Workshops de co-criação com stakeholders e times de produto.

Startup Criativa — Designer Júnior | 2018 – 2020
• Criação de interfaces para web e mobile.
• Edição de imagens e ilustrações vetoriais.
• Suporte na manutenção de design system.

EDUCAÇÃO
Universidade Federal da Bahia — Design | 2018

HABILIDADES TÉCNICAS
• Ferramentas: Figma, Adobe XD, Sketch, Adobe Illustrator, Photoshop
• Métodos: Pesquisa de usuários, testes de usabilidade, wireframing, prototipação
• Conhecimentos: HTML5, CSS3 (básico), JavaScript (básico)
• Acessibilidade: WCAG 2.1
• Idiomas: Português (nativo), Inglês (intermediário)

CERTIFICAÇÕES
• Google UX Design Professional Certificate — 2021
""",
    },
    {
        "nome": "Igor Alves",
        "arquivo": "08_igor_alves_backend_senior.pdf",
        "conteudo": """
IGOR ALVES
Arquiteto de Software / Backend Sênior
Email: igor.alves@email.com | Telefone: (11) 92222-8888 | LinkedIn: linkedin.com/in/igor-alves
Local: São Paulo, SP

RESUMO PROFISSIONAL
Arquiteto de Software com 9 anos de experiência em projetos de grande escala, microsserviços,
arquitetura orientada a eventos e padrões de design. Experiência profunda com Python, Go, Java,
PostgreSQL, Redis, Kafka e AWS. Inglês fluente, liderança de times técnicos e revisão de código.

EXPERIÊNCIA
Grandes Sistemas SA — Arquiteto de Software | 2018 – Presente
• Projeto e evolução de arquitetura de microsserviços (Python, Go, Java).
• Comunicação assíncrona com Apache Kafka e RabbitMQ.
• Modelagem de dados relacional e não relacional (PostgreSQL, MongoDB, Redis, Elasticsearch).
• Implantação em AWS (ECS, EKS, RDS, SQS, S3, CloudWatch).
• Liderança de squads (6–8 pessoas), code review, definição de padrões técnicos.
• Inglês fluente em arquitetura e revisões com times globais.

Banco Digital — Desenvolvedor Backend Sênior | 2014 – 2018
• APIs REST de alta performance em Python (Django) e Go.
• Otimização de consultas SQL e modelagem de dados.
• Integração com gateways de pagamento e sistemas bancários legados.

EDUCAÇÃO
Universidade de São Paulo — Engenharia da Computação | 2014
MBA em Arquitetura de Software — FIAP | 2017

HABILIDADES TÉCNICAS
• Linguagens: Python (avançado), Go (avançado), Java (intermediário), SQL
• Frameworks: Django, FastAPI, Gin, Spring Boot
• Bancos: PostgreSQL, MongoDB, Redis, Elasticsearch
• Mensageria: Apache Kafka, RabbitMQ, AWS SQS
• Nuvem: AWS (ECS, EKS, RDS, Lambda, S3, CloudWatch, IAM)
• Idiomas: Português (nativo), Inglês (fluente)

CERTIFICAÇÕES
• AWS Certified Solutions Architect — Professional — 2020
• Certified Kubernetes Administrator (CKA) — 2019
""",
    },
    {
        "nome": "Juliana Pereira",
        "arquivo": "09_juliana_pereira_frontend_pleno.pdf",
        "conteudo": """
JULIANA PEREIRA
Desenvolvedora Frontend Pleno
Email: juliana.pereira@email.com | Telefone: (11) 91111-9999 | LinkedIn: linkedin.com/in/juliana-pereira
Local: Recife, PE

RESUMO PROFISSIONAL
Desenvolvedora Frontend com 3 anos de experiência em React, TypeScript e interfaces responsivas.
Criação de componentes reutilizáveis, integração com APIs REST e consumo de GraphQL. Inglês
intermediário, leitura técnica em inglês.

EXPERIÊNCIA
Web Agency — Desenvolvedora Frontend Pleno | 2022 – Presente
• Desenvolvimento de interfaces com React 18, TypeScript e Tailwind CSS.
• Consumo de APIs REST e GraphQL (Apollo Client).
• Componentes reutilizáveis e documentação com Storybook.
• Testes com Jest e React Testing Library.
• Colaboração com designers via Figma (handoff).

Startup Digital — Desenvolvedora Frontend Júnior | 2021 – 2022
• Criação de landing pages e sites institucionais.
• Integração com formulários e APIs de terceiros.
• Manutenção de código legado em jQuery.

EDUCAÇÃO
Universidade Federal de Pernambuco — Ciência da Computação | 2021

HABILIDADES TÉCNICAS
• Linguagens: TypeScript (intermediário), JavaScript (intermediário), HTML5, CSS3
• Frameworks: React, Next.js (básico), Tailwind CSS
• Estado: React Query, Zustand (básico)
• Testes: Jest, React Testing Library
• Ferramentas: Git, Figma, Storybook, Vercel
• Idiomas: Português (nativo), Inglês (intermediário)

CERTIFICAÇÕES
• Responsive Web Design — freeCodeCamp — 2021
""",
    },
    {
        "nome": "Lucas Ferreira",
        "arquivo": "10_lucas_ferreira_data_engineer.pdf",
        "conteudo": """
LUCAS FERREIRA
Data Engineer
Email: lucas.ferreira@email.com | Telefone: (11) 90000-0000 | LinkedIn: linkedin.com/in/lucas-ferreira
Local: Campinas, SP

RESUMO PROFISSIONAL
Data Engineer com 4 anos de experiência em construção de pipelines de dados, ETL/ELT, data
warehouses e data lakes. Experiência com Python, PySpark, Airflow, SQL, AWS (Glue, Athena, S3)
e banco de dados PostgreSQL. Inglês intermediário.

EXPERIÊNCIA
Data Platform — Data Engineer Pleno | 2021 – Presente
• Pipelines de ingestão e transformação com PySpark e Apache Airflow.
• Data warehouse em Amazon Redshift e data lake em S3.
• Jobs ETL/ELT com AWS Glue e consultas com Athena.
• Modelagem dimensional (star schema, snowflake) em PostgreSQL.
• Monitoramento de pipelines e alertas com CloudWatch.

Insights Co — Estagiário de Dados | 2019 – 2021
• Consultas SQL e extração de dados para relatórios.
• Suporte na manutenção de scripts Python de ETL.
• Documentação de fontes de dados e dicionário de dados.

EDUCAÇÃO
Universidade Estadual de Campinas — Engenharia da Computação | 2021

HABILIDADES TÉCNICAS
• Linguagens: Python (intermediário), SQL, Scala (básico)
• Big Data: PySpark, Apache Airflow, AWS Glue, Amazon Athena
• Nuvem: AWS (S3, Redshift, Glue, Athena, CloudWatch, IAM)
• Bancos: PostgreSQL, Amazon Redshift, MongoDB
• Ferramentas: Git, Docker, dbt, Tableau (básico)
• Idiomas: Português (nativo), Inglês (intermediário)

CERTIFICAÇÕES
• AWS Data Analytics Specialty — 2022
""",
    },
    {
        "nome": "Mariana Souza",
        "arquivo": "11_mariana_souza_qa_senior.pdf",
        "conteudo": """
MARIANA SOUZA
QA Lead / Automação Sênior
Email: mariana.souza@email.com | Telefone: (11) 89999-1111 | LinkedIn: linkedin.com/in/mariana-souza
Local: São Paulo, SP

RESUMO PROFISSIONAL
QA Lead com 7 anos de experiência em automação de testes, estratégia de qualidade, testes de
API, mobile e performance. Liderança de time de QA, definição de processos de teste e métricas
de qualidade. Inglês avançado.

EXPERIÊNCIA
QualiTech — QA Lead | 2020 – Presente
• Liderança de time de 5 QAs (manual e automação).
• Estratégia de automação com Cypress, Playwright e RestAssured.
• Testes de API (REST/GraphQL) e de desempenho (k6, JMeter).
• Métricas de qualidade (taxa de defeitos, cobertura de automação, MTTR).
• Integração CI/CD com GitHub Actions e Jenkins.
• Inglês avançado em reuniões com clientes internacionais.

SoftQuality — Analista de QA Pleno | 2016 – 2020
• Automação de testes funcionais com Selenium e Java.
• Testes de API com Postman e Newman.
• Gestão de casos de prova e defeitos no Jira.

EDUCAÇÃO
Pontifícia Universidade Católica de São Paulo — Sistemas de Informação | 2016

HABILIDADES TÉCNICAS
• Automação: Cypress, Playwright, Selenium, RestAssured, Appium
• API: Postman, Newman, RestAssured, GraphQL
• Performance: k6, JMeter, Gatling (básico)
• Gestão: Jira, Azure DevOps, TestRail
• CI/CD: GitHub Actions, Jenkins, GitLab CI
• Linguagens: JavaScript, TypeScript, Java, Python (básico)
• Idiomas: Português (nativo), Inglês (avançado)

CERTIFICAÇÕES
• ISTQB Advanced Level Test Manager — 2021
• Certified Selenium Professional — 2019
""",
    },
    {
        "nome": "Rafael Gomes",
        "arquivo": "12_rafael_gomes_fullstack.pdf",
        "conteudo": """
RAFAEL GOMES
Desenvolvedor Full Stack
Email: rafael.gomes@email.com | Telefone: (11) 88888-2222 | LinkedIn: linkedin.com/in/rafael-gomes
Local: São Paulo, SP

RESUMO PROFISSIONAL
Desenvolvedor Full Stack com 5 anos de experiência em desenvolvimento de aplicações web completas,
do front-end ao back-end. Experiência com React, Node.js, Python (Django/FastAPI), PostgreSQL
e MongoDB. Inglês intermediário-avançado.

EXPERIÊNCIA
Digital Solutions — Desenvolvedor Full Stack Pleno | 2021 – Presente
• Desenvolvimento de aplicações web com React (front-end) e Node.js/Express (back-end).
• APIs RESTful com Python (FastAPI, Django REST Framework) e Node.js.
• Bancos de dados: PostgreSQL, MongoDB, Redis.
• Autenticação e autorização (JWT, OAuth2).
• Implantação em AWS (EC2, S3, RDS) e Docker.

Web Devs — Desenvolvedor Web Júnior | 2019 – 2021
• Manutenção de sites em WordPress e PHP.
• Criação de interfaces com HTML, CSS e JavaScript puro.
• Suporte a banco de dados MySQL.

EDUCAÇÃO
Faculdade Impacta — Análise e Desenvolvimento de Sistemas | 2019

HABILIDADES TÉCNICAS
• Front-end: React, HTML5, CSS3, JavaScript, Tailwind CSS
• Back-end: Node.js, Express, Python, Django, FastAPI
• Bancos: PostgreSQL, MongoDB, MySQL, Redis
• Autenticação: JWT, OAuth2, Passport.js
• Nuvem: AWS (EC2, S3, RDS), Docker
• Idiomas: Português (nativo), Inglês (intermediário-avançado)

CERTIFICAÇÕES
• AWS Cloud Practitioner — 2022
""",
    },
]


def _sanitize_texto(texto: str) -> str:
    """Substitui caracteres Unicode fora do conjunto Latin-1 por equivalentes ASCII."""
    substituicoes = {
        "\u2014": "-",  # em dash
        "\u2013": "-",  # en dash
        "\u2019": "'",  # right single quotation mark
        "\u2018": "'",  # left single quotation mark
        "\u201c": '"',  # right double quotation mark
        "\u201d": '"',  # left double quotation mark
        "\u2022": "-",  # bullet
        "\u2026": "...",  # ellipsis
        "\u00a0": " ",  # non-breaking space
    }
    for orig, repl in substituicoes.items():
        texto = texto.replace(orig, repl)
    return texto


class CurriculoPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(50, 50, 50)
        self.cell(0, 8, "TalentMatch AI - Currículo Fictício", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 6, f"Página {self.page_no()}", align="C")


def gerar_curriculos():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for item in CURRICULOS:
        pdf = CurriculoPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        linhas = item["conteudo"].strip().split("\n")
        for linha in linhas:
            linha = linha.strip()
            if not linha:
                pdf.ln(2)
                continue

            # Detecta seções principais (linhas em MAIÚSCULAS curtas)
            if linha.isupper() and len(linha) < 40 and not linha.startswith(("•", "Email", "Telefone", "LinkedIn", "Local")):
                pdf.set_font("Helvetica", "B", 12)
                pdf.set_text_color(30, 60, 120)
                pdf.cell(0, 8, _sanitize_texto(linha), new_x="LMARGIN", new_y="NEXT")
                pdf.ln(1)
            elif linha.startswith("•"):
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(0, 0, 0)
                pdf.multi_cell(0, 6, _sanitize_texto(linha))
                pdf.ln(1)
            elif "|" in linha and ("Email" in linha or "Telefone" in linha or "LinkedIn" in linha or "Local" in linha):
                pdf.set_font("Helvetica", "", 9)
                pdf.set_text_color(80, 80, 80)
                pdf.cell(0, 5, _sanitize_texto(linha), new_x="LMARGIN", new_y="NEXT")
            else:
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(0, 0, 0)
                pdf.multi_cell(0, 6, _sanitize_texto(linha))
                pdf.ln(1)

        caminho = os.path.join(OUTPUT_DIR, item["arquivo"])
        pdf.output(caminho)
        print(f"[OK] Gerado: {caminho}")

    print(f"\nTotal de {len(CURRICULOS)} currículos gerados em: {os.path.abspath(OUTPUT_DIR)}")


if __name__ == "__main__":
    gerar_curriculos()
