from typing import Any, Dict, List

CAREER_CATEGORIES: List[str] = [
    "Artificial Intelligence",
    "Machine Learning",
    "Data Science",
    "Software Development",
    "Web Development",
    "Cybersecurity",
    "Cloud Computing",
    "Business Analytics",
    "UI/UX Design",
    "DevOps & Site Reliability",
]

CAREER_CATALOG: List[Dict[str, Any]] = [
    {
        "career_title": "AI / LLM Application Engineer",
        "category": "Artificial Intelligence",
        "description": "Design and deploy intelligent applications powered by large language models, retrieval-augmented generation, prompt engineering, and evaluation pipelines.",
        "required_skills": ["Python", "FastAPI", "REST API", "SQL", "Prompt Engineering", "LLM Evaluation", "Git", "Docker"],
        "nice_to_have": ["Vector Databases", "TypeScript", "PyTorch", "CI/CD"],
        "educational_requirements": "B.Tech / B.E. / B.Sc. in Computer Science, AI & Data Science, IT, or equivalent portfolio.",
        "recommended_projects": [
            "Build a domain-specific RAG Q&A assistant with citation verification and evaluation metrics.",
            "Create an AI-powered document analyzer using FastAPI and structured JSON validation.",
        ],
        "learning_resources": [
            {"title": "Python Official Documentation", "provider": "Python Software Foundation", "url": "https://docs.python.org/3/", "type": "documentation"},
            {"title": "FastAPI Official Documentation", "provider": "Tiangolo / FastAPI", "url": "https://fastapi.tiangolo.com/", "type": "documentation"},
            {"title": "OpenRouter API Documentation", "provider": "OpenRouter", "url": "https://openrouter.ai/docs/quickstart", "type": "documentation"},
        ],
        "esco_onet_reference": "O*NET 15-1252.00 (Software Developers) / ESCO ICT Intelligent Systems Specialist",
    },
    {
        "career_title": "Machine Learning Engineer",
        "category": "Machine Learning",
        "description": "Train, validate, optimize, and productionize supervised and deep learning models with reproducible pipelines and monitoring.",
        "required_skills": ["Python", "NumPy", "Pandas", "Scikit-Learn", "Machine Learning", "Deep Learning", "PyTorch", "Statistics", "SQL"],
        "nice_to_have": ["Docker", "MLflow", "FastAPI", "Git"],
        "educational_requirements": "B.Tech / M.Tech / B.Sc. in CS, AI/ML, Mathematics, or Statistics.",
        "recommended_projects": [
            "End-to-end churn prediction pipeline with cross-validation, feature engineering, and FastAPI inference.",
            "Image classification or NLP sentiment classifier trained in PyTorch with error analysis.",
        ],
        "learning_resources": [
            {"title": "Scikit-Learn User Guide", "provider": "Scikit-Learn", "url": "https://scikit-learn.org/stable/user_guide.html", "type": "documentation"},
            {"title": "PyTorch Tutorials", "provider": "PyTorch", "url": "https://pytorch.org/tutorials/", "type": "documentation"},
            {"title": "NumPy Documentation", "provider": "NumPy", "url": "https://numpy.org/doc/stable/", "type": "documentation"},
        ],
        "esco_onet_reference": "O*NET 15-2051.00 (Data Scientists) / ESCO Machine Learning Engineer",
    },
    {
        "career_title": "Data Scientist",
        "category": "Data Science",
        "description": "Extract actionable insights from complex datasets using statistical modeling, machine learning, experimentation, and clear data storytelling.",
        "required_skills": ["Python", "NumPy", "Pandas", "SQL", "Statistics", "Machine Learning", "Data Visualization", "Deep Learning"],
        "nice_to_have": ["Matplotlib", "Seaborn", "Power BI", "Scikit-Learn"],
        "educational_requirements": "Degree in Data Science, Computer Science, Statistics, Mathematics, or Engineering.",
        "recommended_projects": [
            "Exploratory analysis and predictive modeling on public socio-economic or placement datasets.",
            "Customer segmentation and A/B test analysis notebook with clear business recommendations.",
        ],
        "learning_resources": [
            {"title": "Pandas User Guide", "provider": "PyData", "url": "https://pandas.pydata.org/docs/user_guide/index.html", "type": "documentation"},
            {"title": "Scikit-Learn Documentation", "provider": "Scikit-Learn", "url": "https://scikit-learn.org/stable/", "type": "documentation"},
            {"title": "PostgreSQL Documentation", "provider": "PostgreSQL Global Development Group", "url": "https://www.postgresql.org/docs/", "type": "documentation"},
        ],
        "esco_onet_reference": "O*NET 15-2051.00 (Data Scientists) / ESCO 2511 (Data Scientist)",
    },
    {
        "career_title": "Full-Stack Software Engineer",
        "category": "Software Development",
        "description": "Architect and build reliable backend services, databases, and responsive frontend applications with automated testing.",
        "required_skills": ["Python", "JavaScript", "TypeScript", "React", "SQL", "PostgreSQL", "REST API", "Git"],
        "nice_to_have": ["Next.js", "FastAPI", "Docker", "Linux"],
        "educational_requirements": "B.Tech / B.E. / MCA / B.Sc. in Computer Science or Software Engineering.",
        "recommended_projects": [
            "Multi-user SaaS task & analytics web app with authentication, PostgreSQL, and automated tests.",
            "RESTful microservice backend with Docker Compose and Swagger/OpenAPI docs.",
        ],
        "learning_resources": [
            {"title": "React Official Learn Guide", "provider": "Meta / React", "url": "https://react.dev/learn", "type": "documentation"},
            {"title": "Next.js Documentation", "provider": "Vercel", "url": "https://nextjs.org/docs", "type": "documentation"},
            {"title": "FastAPI Documentation", "provider": "FastAPI", "url": "https://fastapi.tiangolo.com/", "type": "documentation"},
        ],
        "esco_onet_reference": "O*NET 15-1252.00 (Software Developers) / ESCO 2512.4 (Software Developer)",
    },
    {
        "career_title": "Frontend & Web Developer",
        "category": "Web Development",
        "description": "Craft fast, accessible, responsive user interfaces and modern web applications with strong UX craftsmanship.",
        "required_skills": ["HTML", "CSS", "JavaScript", "TypeScript", "React", "Next.js", "Tailwind CSS", "Git"],
        "nice_to_have": ["REST API", "Figma", "Accessibility", "Testing"],
        "educational_requirements": "Computer Science / IT degree or demonstrable portfolio of deployed web applications.",
        "recommended_projects": [
            "Responsive SaaS dashboard with accessible keyboard navigation and interactive charts.",
            "Interactive portfolio & resume showcase deployed with Lighthouse score > 90.",
        ],
        "learning_resources": [
            {"title": "MDN Web Docs", "provider": "Mozilla", "url": "https://developer.mozilla.org/en-US/", "type": "documentation"},
            {"title": "TypeScript Handbook", "provider": "Microsoft", "url": "https://www.typescriptlang.org/docs/handbook/intro.html", "type": "documentation"},
            {"title": "Tailwind CSS Docs", "provider": "Tailwind Labs", "url": "https://tailwindcss.com/docs", "type": "documentation"},
        ],
        "esco_onet_reference": "O*NET 15-1254.00 (Web Developers) / ESCO 2513 (Web and Multimedia Developers)",
    },
    {
        "career_title": "Cybersecurity Analyst",
        "category": "Cybersecurity",
        "description": "Protect applications, networks, and cloud infrastructure through vulnerability assessment, threat monitoring, and secure engineering.",
        "required_skills": ["Cybersecurity", "Network Security", "Linux", "Python", "OWASP", "Wireshark", "Penetration Testing"],
        "nice_to_have": ["Docker", "Cloud Security", "SQL", "Scripting"],
        "educational_requirements": "B.Tech in Cybersecurity, CSE, IT, or recognized security certifications.",
        "recommended_projects": [
            "Web application security audit report against OWASP Top 10 vulnerabilities.",
            "Automated log anomaly detector in Python for SSH/HTTP access logs.",
        ],
        "learning_resources": [
            {"title": "OWASP Top Ten Project", "provider": "OWASP Foundation", "url": "https://owasp.org/www-project-top-ten/", "type": "documentation"},
            {"title": "NIST Cybersecurity Framework", "provider": "NIST", "url": "https://www.nist.gov/cyberframework", "type": "standard"},
        ],
        "esco_onet_reference": "O*NET 15-1212.00 (Information Security Analysts) / ESCO 2529 (Cyber Security Specialist)",
    },
    {
        "career_title": "Cloud & DevOps Engineer",
        "category": "Cloud Computing",
        "description": "Design scalable cloud architectures, automate deployments with CI/CD, and manage containers and infrastructure as code.",
        "required_skills": ["Linux", "Docker", "Kubernetes", "AWS", "CI/CD", "Git", "Python", "Terraform"],
        "nice_to_have": ["PostgreSQL", "Monitoring", "Networking"],
        "educational_requirements": "B.Tech / B.E. in CS, IT, ECE, or cloud architecture training.",
        "recommended_projects": [
            "Containerize a multi-tier FastAPI + Next.js + PostgreSQL app with automated CI/CD testing.",
            "Deploy a cloud microservice using Terraform modules and health checks.",
        ],
        "learning_resources": [
            {"title": "Docker Official Documentation", "provider": "Docker", "url": "https://docs.docker.com/", "type": "documentation"},
            {"title": "Kubernetes Documentation", "provider": "CNCF / Kubernetes", "url": "https://kubernetes.io/docs/home/", "type": "documentation"},
            {"title": "AWS Documentation", "provider": "Amazon Web Services", "url": "https://docs.aws.amazon.com/", "type": "documentation"},
        ],
        "esco_onet_reference": "O*NET 15-1244.00 (Network and Computer Systems Administrators) / ESCO Cloud Engineer",
    },
    {
        "career_title": "Business & Data Analyst",
        "category": "Business Analytics",
        "description": "Translate business questions into SQL queries, KPI dashboards, and structured insights that guide product and operations decisions.",
        "required_skills": ["SQL", "Excel", "Power BI", "Tableau", "Python", "Pandas", "Data Visualization", "Communication"],
        "nice_to_have": ["Statistics", "PostgreSQL", "Presentation"],
        "educational_requirements": "B.Tech, BBA, B.Com, B.Sc., or MBA with analytical coursework.",
        "recommended_projects": [
            "Sales & cohort retention dashboard built with SQL + Power BI/Tableau.",
            "Campus placement trend analysis report with clear executive metrics.",
        ],
        "learning_resources": [
            {"title": "PostgreSQL SQL Tutorial", "provider": "PostgreSQL", "url": "https://www.postgresql.org/docs/current/tutorial.html", "type": "documentation"},
            {"title": "Microsoft Power BI Documentation", "provider": "Microsoft", "url": "https://learn.microsoft.com/en-us/power-bi/", "type": "documentation"},
        ],
        "esco_onet_reference": "O*NET 15-2041.00 (Statisticians / Business Intelligence Analysts) / ESCO 2421",
    },
    {
        "career_title": "UI/UX Product Designer",
        "category": "UI/UX Design",
        "description": "Research user needs, design wireframes and design systems, and build high-contrast interactive prototypes for web and mobile products.",
        "required_skills": ["Figma", "UI/UX", "Wireframing", "Prototyping", "Communication", "HTML", "CSS"],
        "nice_to_have": ["Tailwind CSS", "Accessibility", "React"],
        "educational_requirements": "Design, Computer Science, HCI, or strong portfolio of case studies.",
        "recommended_projects": [
            "Complete UX case study redesigning a student career portal with usability testing.",
            "Reusable dark-mode SaaS component library and interactive prototype in Figma.",
        ],
        "learning_resources": [
            {"title": "Figma Learn Design & Help Center", "provider": "Figma", "url": "https://help.figma.com/hc/en-us", "type": "documentation"},
            {"title": "W3C Web Accessibility Initiative (WAI)", "provider": "W3C", "url": "https://www.w3.org/WAI/fundamentals/accessibility-intro/", "type": "standard"},
        ],
        "esco_onet_reference": "O*NET 15-1255.00 (Web and Digital Interface Designers) / ESCO UX Designer",
    },
]


def find_career_template(target_role: str) -> Dict[str, Any]:
    target_lower = (target_role or "").strip().lower()
    for item in CAREER_CATALOG:
        if item["career_title"].lower() == target_lower or target_lower in item["career_title"].lower():
            return item
    for item in CAREER_CATALOG:
        if item["category"].lower() in target_lower or any(w in item["career_title"].lower() for w in target_lower.split()):
            return item
    # Default to Data Scientist or Full-Stack depending on keywords
    if "data" in target_lower or "ml" in target_lower or "ai" in target_lower:
        return CAREER_CATALOG[2]
    return CAREER_CATALOG[3]
