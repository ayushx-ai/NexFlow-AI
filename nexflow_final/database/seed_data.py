"""Career-pathway dataset + idempotent seeding.

Required skills may use "A|B|C" to mean "any one of these" (for example a
programming language). Every record is plain, editable data - the scoring
engine reads these fields, nothing is hard-coded elsewhere.
"""
from datetime import datetime, timezone

PROG = "Python|Java|C++|JavaScript"
TECH_EDU = ["bca", "mca", "b.tech", "btech", "m.tech", "computer", "information technology", "it", "software", "engineering", "bsc cs", "science"]
BIZ_EDU = ["bca", "mca", "bba", "mba", "commerce", "management", "economics", "computer", "information technology", "it", "business"]
DESIGN_EDU = ["design", "arts", "multimedia", "animation", "bca", "computer", "information technology", "it"]


def _c(slug, title, domain, description, required, nice, interests, edu, min_level, goals, tools, prereq, projects, steps):
    return {
        "slug": slug, "title": title, "domain": domain, "description": description,
        "required_skills": required, "nice_to_have_skills": nice,
        "relevant_interests": interests, "education_fields": edu, "min_education_level": min_level,
        "goal_keywords": goals, "tools": tools, "prerequisites": prereq,
        "project_ideas": projects, "next_steps": steps,
    }


CAREERS = [
    _c("software-developer", "Software Developer", "Software Development",
       "Designs, builds, tests and maintains software applications using sound engineering practices.",
       [PROG, "Data Structures", "Algorithms", "OOP", "Git", "Problem Solving", "SQL"], ["REST APIs", "Testing", "Linux"],
       ["Software Development", "Web Development", "Problem Solving"], TECH_EDU, "Undergraduate",
       ["software", "developer", "programmer", "coding", "engineer"],
       ["VS Code", "Git & GitHub", "Postman", "SQLite/MySQL"], ["Basic logic building", "One programming language", "Command line basics"],
       ["Library management system", "Task manager with login", "Console-based banking app with file storage"],
       ["Solve 50 beginner DSA problems", "Build and publish a small project on GitHub", "Practice explaining your code aloud"]),
    _c("frontend-developer", "Frontend Developer", "Software Development",
       "Builds the visual, interactive parts of websites and web apps that users see and use.",
       ["HTML", "CSS", "JavaScript", "Git", "Responsive Design", "REST APIs"], ["React", "TypeScript", "Figma", "Accessibility"],
       ["Web Development", "Design", "Software Development"], TECH_EDU + DESIGN_EDU, "Undergraduate",
       ["frontend", "front-end", "web developer", "website", "ui developer"],
       ["VS Code", "Chrome DevTools", "React", "Figma"], ["Basic HTML structure", "Understanding of how browsers work"],
       ["Responsive portfolio website", "Weather app using a public API", "E-commerce product page with cart"],
       ["Clone 3 real websites pixel-perfect", "Learn one framework (React) properly", "Deploy every project on Netlify/Vercel/Render"]),
    _c("backend-developer", "Backend Developer", "Software Development",
       "Creates the server-side logic, APIs and databases that power applications.",
       [PROG, "SQL", "REST APIs", "Git", "Databases", "Data Structures"], ["Flask", "Node.js", "MongoDB", "Docker", "Authentication"],
       ["Software Development", "Databases", "Web Development"], TECH_EDU, "Undergraduate",
       ["backend", "back-end", "api", "server", "developer"],
       ["Flask/Django/Express", "Postman", "MongoDB/MySQL", "Docker"], ["One backend-capable language", "Basic SQL queries", "HTTP basics"],
       ["REST API for a notes app with JWT auth", "URL shortener with analytics", "Blog backend with roles and pagination"],
       ["Build a CRUD API with authentication", "Learn indexing and query optimisation", "Write tests for your API"]),
    _c("full-stack-developer", "Full Stack Developer", "Software Development",
       "Works across frontend, backend and database to deliver complete web products.",
       ["HTML", "CSS", "JavaScript", "SQL|MongoDB", "REST APIs", "Git", "Python|Node.js|Java"], ["React", "Flask", "Docker", "TypeScript", "Authentication"],
       ["Web Development", "Software Development", "Databases"], TECH_EDU, "Undergraduate",
       ["full stack", "full-stack", "fullstack", "web", "startup"],
       ["React", "Flask/Node.js", "MongoDB/PostgreSQL", "Git & GitHub", "Render/Vercel"], ["HTML/CSS/JS basics", "One backend language"],
       ["Career guidance web app (like NexFlow AI)", "Expense tracker with charts", "Real-time chat app"],
       ["Build one complete app end-to-end and deploy it", "Learn authentication and security basics", "Write a clear README for every project"]),
    _c("data-analyst", "Data Analyst", "Data & AI",
       "Collects, cleans and analyses data to answer business questions and present insights.",
       ["SQL", "Excel", "Data Analysis", "Data Visualization", "Statistics", "Communication"], ["Python", "Power BI", "Pandas", "Tableau"],
       ["Data Science", "Data Analytics", "Business", "Finance"], TECH_EDU + BIZ_EDU, "Undergraduate",
       ["data analyst", "analytics", "insights", "business intelligence", "bi"],
       ["Excel", "SQL", "Power BI/Tableau", "Python (Pandas)"], ["Basic statistics", "Comfort with spreadsheets"],
       ["Sales dashboard in Power BI", "Exploratory analysis of a Kaggle dataset", "SQL case study with business questions"],
       ["Finish 3 end-to-end analysis projects", "Learn to tell a story with charts", "Practice SQL joins and window functions"]),
    _c("data-scientist", "Data Scientist", "Data & AI",
       "Builds statistical and machine-learning models to find patterns and make predictions.",
       ["Python", "Statistics", "Machine Learning", "Pandas", "SQL", "Data Visualization", "NumPy"], ["Deep Learning", "Scikit-learn", "TensorFlow", "PyTorch"],
       ["Data Science", "Artificial Intelligence", "Machine Learning", "Research"], TECH_EDU, "Undergraduate",
       ["data scientist", "data science", "machine learning", "analytics", "research"],
       ["Python", "Jupyter", "Scikit-learn", "Pandas", "Matplotlib"], ["Python basics", "School-level maths and probability"],
       ["House price prediction", "Customer churn classification", "Sentiment analysis of reviews"],
       ["Complete a ML course and apply it on Kaggle", "Learn feature engineering and model evaluation", "Write one project as a blog post"]),
    _c("ai-ml-engineer", "AI/ML Engineer", "Data & AI",
       "Designs, trains and deploys machine-learning and AI systems into real products.",
       ["Python", "Machine Learning", "Deep Learning", "Statistics", "NumPy", "Git", "Problem Solving"], ["TensorFlow", "PyTorch", "Docker", "MLOps", "Cloud Computing"],
       ["Artificial Intelligence", "Machine Learning", "Data Science", "Research"], TECH_EDU, "Undergraduate",
       ["ai", "ml", "artificial intelligence", "machine learning", "deep learning", "engineer"],
       ["Python", "PyTorch/TensorFlow", "Scikit-learn", "Docker", "Hugging Face"], ["Python", "Linear algebra and probability basics"],
       ["Image classifier deployed as an API", "Chatbot using an LLM API", "Recommendation system"],
       ["Build and deploy one model behind an API", "Understand how LLM APIs work", "Read and re-implement one paper"]),
    _c("cybersecurity-analyst", "Cybersecurity Analyst", "Security",
       "Protects systems and data by finding vulnerabilities, monitoring threats and responding to incidents.",
       ["Networking", "Linux", "Security Fundamentals", "Ethical Hacking", "Problem Solving", "Python|Bash|Scripting"], ["Cryptography", "Penetration Testing", "SIEM", "Network Security", "Web Security"],
       ["Cybersecurity", "Networking", "Research"], TECH_EDU, "Undergraduate",
       ["security", "cyber", "hacker", "red team", "penetration", "soc", "ethical hacking"],
       ["Kali Linux", "Wireshark", "Nmap", "Burp Suite", "TryHackMe/Hack The Box"], ["Networking basics (TCP/IP)", "Linux command line"],
       ["Home lab with vulnerable VMs", "Port scanner in Python", "Write-ups of CTF challenges"],
       ["Solve beginner rooms on TryHackMe", "Learn OWASP Top 10", "Publish CTF write-ups to build credibility"]),
    _c("cloud-engineer", "Cloud Engineer", "Cloud & Infrastructure",
       "Designs, deploys and manages applications and infrastructure on cloud platforms.",
       ["Cloud Computing", "Linux", "Networking", "Docker", "Scripting|Python", "Security Fundamentals"], ["Terraform", "Kubernetes", "CI/CD", "AWS", "Azure"],
       ["Cloud Computing", "Networking", "DevOps"], TECH_EDU, "Undergraduate",
       ["cloud", "aws", "azure", "infrastructure", "engineer"],
       ["AWS/Azure/GCP", "Terraform", "Docker", "Linux"], ["Linux basics", "Networking basics", "A cloud free-tier account"],
       ["Host a static + dynamic site on AWS", "Infrastructure as code for a 3-tier app", "Cost-optimised serverless API"],
       ["Earn one entry-level cloud certification", "Deploy a real app on a free tier", "Learn IAM and billing alerts first"]),
    _c("database-administrator", "Database Administrator", "Cloud & Infrastructure",
       "Keeps databases fast, secure, available and well-backed-up.",
       ["SQL", "Databases", "Database Design", "Backup & Recovery", "Linux", "Problem Solving"], ["MongoDB", "Performance Tuning", "Scripting", "Cloud Computing"],
       ["Databases", "Data Science", "Software Development"], TECH_EDU, "Undergraduate",
       ["database", "dba", "sql", "oracle", "data engineer"],
       ["MySQL/PostgreSQL", "Oracle", "MongoDB", "pgAdmin"], ["Strong SQL basics", "Understanding of normalisation"],
       ["Design a normalised schema for a college ERP", "Automate backups with a script", "Query-performance tuning report"],
       ["Practise advanced SQL daily", "Learn indexing and execution plans", "Set up backup + restore on your own machine"]),
    _c("ui-ux-designer", "UI/UX Designer", "Design",
       "Researches user needs and designs intuitive, attractive digital interfaces.",
       ["UI Design", "UX Research", "Wireframing", "Prototyping", "Figma", "Communication"], ["HTML", "CSS", "Accessibility", "Design Systems"],
       ["Design", "Web Development", "Research"], DESIGN_EDU, "Undergraduate",
       ["design", "designer", "ux", "ui", "creative", "product design"],
       ["Figma", "Miro", "Adobe XD", "Maze"], ["Eye for layout and colour", "Basic user-research methods"],
       ["Redesign an existing app with a case study", "Design system in Figma", "Usability test report"],
       ["Build 3 case studies with problem -> process -> result", "Learn accessibility basics", "Get feedback on Behance/Dribbble"]),
    _c("business-analyst", "Business Analyst", "Business & Management",
       "Bridges business and technology by gathering requirements and recommending solutions.",
       ["Requirement Analysis", "Communication", "Data Analysis", "Documentation", "Problem Solving", "SQL|Excel"], ["Power BI", "Agile", "Stakeholder Management", "Process Modelling"],
       ["Business", "Management", "Finance", "Data Analytics"], BIZ_EDU, "Undergraduate",
       ["business analyst", "business", "management", "consulting", "product"],
       ["Excel", "SQL", "Jira", "Lucidchart/Draw.io", "Power BI"], ["Good written and spoken communication", "Basic spreadsheet skills"],
       ["Requirements document for a food-delivery app", "Process-flow diagram of a college admission system", "KPI dashboard"],
       ["Practise writing user stories", "Learn BPMN/flowchart tools", "Do a mock stakeholder interview"]),
    _c("mobile-app-developer", "Mobile App Developer", "Software Development",
       "Builds apps for Android and iOS devices that are fast and easy to use.",
       ["Kotlin|Java|Swift|Dart", "Flutter|Android|React Native", "Git", "REST APIs", "UI Design", "Data Structures"], ["Firebase", "SQLite", "State Management", "Testing"],
       ["Mobile Apps", "Software Development", "Design"], TECH_EDU, "Undergraduate",
       ["mobile", "android", "ios", "app developer", "flutter"],
       ["Android Studio", "Flutter", "Firebase", "Postman"], ["One OOP language", "Basics of UI layouts"],
       ["To-do app with offline storage", "Expense tracker app", "News reader using a public API"],
       ["Ship one app to a store/test track", "Learn state management", "Read other open-source apps"]),
    _c("devops-engineer", "DevOps Engineer", "Cloud & Infrastructure",
       "Automates building, testing, deploying and monitoring software to ship faster and safer.",
       ["Linux", "Git", "CI/CD", "Docker", "Scripting|Python", "Cloud Computing", "Networking"], ["Kubernetes", "Terraform", "Monitoring", "Ansible"],
       ["DevOps", "Cloud Computing", "Software Development"], TECH_EDU, "Undergraduate",
       ["devops", "automation", "sre", "infrastructure", "deployment"],
       ["Jenkins/GitHub Actions", "Docker", "Kubernetes", "Terraform", "Prometheus/Grafana"], ["Linux and shell basics", "Git workflow"],
       ["CI/CD pipeline for a Flask app", "Dockerise a 3-tier app", "Monitoring dashboard with alerts"],
       ["Automate one real deployment end to end", "Learn Docker before Kubernetes", "Practise troubleshooting broken pipelines"]),
    _c("network-engineer", "Network Engineer", "Cloud & Infrastructure",
       "Plans, builds and maintains the networks that connect devices, offices and data centres.",
       ["Networking", "TCP/IP", "Routing & Switching", "Network Security", "Linux", "Problem Solving"], ["Cisco", "Firewalls", "Scripting", "Cloud Computing"],
       ["Networking", "Cybersecurity", "Cloud Computing"], TECH_EDU, "Undergraduate",
       ["network", "ccna", "infrastructure", "systems"],
       ["Cisco Packet Tracer", "Wireshark", "GNS3", "Linux"], ["OSI/TCP-IP model", "IP addressing and subnetting"],
       ["Office network design in Packet Tracer", "VLAN + inter-VLAN routing lab", "Packet analysis report"],
       ["Practise subnetting daily", "Build labs in Packet Tracer/GNS3", "Work towards CCNA"]),
]


def seed_careers(db):
    """Insert/refresh careers by slug. Safe to run on every start-up."""
    now = datetime.now(timezone.utc)
    # Remove records from the earlier prototype (no slug) so schemas never mix.
    db.careers.delete_many({"slug": {"$exists": False}})
    for c in CAREERS:
        db.careers.update_one({"slug": c["slug"]}, {"$set": {**c, "updated_at": now}, "$setOnInsert": {"created_at": now}}, upsert=True)
    return len(CAREERS)
