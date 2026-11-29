"""Career pathway model with dataset of career options."""
from datetime import datetime, timezone


# Core career dataset - 15 career pathways
CAREER_DATASET = [
    {
        'id': 'software_developer',
        'title': 'Software Developer',
        'description': 'Design, build, and maintain software applications and systems.',
        'required_skills': ['Python', 'Java', 'C++', 'JavaScript', 'Data Structures', 'Algorithms'],
        'relevant_interests': ['Software Development', 'Problem Solving', 'Building Tools'],
        'education_requirements': 'Bachelor\'s in Computer Science or related field',
        'goals': 'Develop scalable, efficient software solutions',
        'tools': ['Git', 'Docker', 'VS Code', 'IntelliJ'],
        'learning_path': 'Start with programming fundamentals, then specialize in a language or framework',
        'prerequisites': ['Basic programming logic', 'Data structures', 'Version control'],
        'next_steps': ['Build a personal project', 'Contribute to open source', 'Prepare for technical interviews']
    },
    {
        'id': 'frontend_developer',
        'title': 'Frontend Developer',
        'description': 'Create user-facing interfaces for web applications using modern JavaScript frameworks.',
        'required_skills': ['HTML', 'CSS', 'JavaScript', 'React', 'CSS Flexbox', 'CSS Grid'],
        'relevant_interests': ['Design', 'User Experience', 'Building Interfaces'],
        'education_requirements': 'Bachelor\'s in CS, Design, or related field',
        'goals': 'Build responsive, accessible, and performant web interfaces',
        'tools': ['Figma', 'React DevTools', 'Chrome DevTools', 'Vite'],
        'learning_path': 'Master HTML/CSS fundamentals, then learn a JavaScript framework',
        'prerequisites': ['HTML structure', 'CSS selectors', 'JavaScript basics'],
        'next_steps': ['Build 3+ responsive websites', 'Learn accessibility best practices', 'Create a portfolio']
    },
    {
        'id': 'backend_developer',
        'title': 'Backend Developer',
        'description': 'Build server-side logic, APIs, and database systems that power applications.',
        'required_skills': ['Python', 'Node.js', 'SQL', 'MongoDB', 'REST APIs', 'Authentication'],
        'relevant_interests': ['Problem Solving', 'Data Management', 'Server Infrastructure'],
        'education_requirements': 'Bachelor\'s in Computer Science or related field',
        'goals': 'Build secure, scalable, and high-performance backend systems',
        'tools': ['Postman', 'MongoDB Compass', 'Docker', 'Nginx'],
        'learning_path': 'Learn a server language, databases, API design, and deployment',
        'prerequisites': ['Programming fundamentals', 'SQL basics', 'HTTP protocol'],
        'next_steps': ['Build a REST API', 'Learn database design', 'Deploy to the cloud']
    },
    {
        'id': 'full_stack_developer',
        'title': 'Full Stack Developer',
        'description': 'Work across the entire stack, from database to user interface.',
        'required_skills': ['Python', 'JavaScript', 'HTML', 'CSS', 'SQL', 'MongoDB', 'REST APIs'],
        'relevant_interests': ['End-to-End Development', 'Versatile Coding', 'Full Ownership'],
        'education_requirements': 'Bachelor\'s in Computer Science or related field',
        'goals': 'Build complete applications from database to UI',
        'tools': ['Git', 'Docker', 'VS Code', 'React', 'Node.js'],
        'learning_path': 'Learn both frontend and backend technologies comprehensively',
        'prerequisites': ['Basic programming', 'SQL', 'HTML/CSS'],
        'next_steps': ['Build a full-stack application', 'Master deployment', 'Contribute to full-stack projects']
    },
    {
        'id': 'data_analyst',
        'title': 'Data Analyst',
        'description': 'Analyze data to help organizations make data-driven decisions.',
        'required_skills': ['SQL', 'Python', 'Data Visualization', 'Statistics', 'Excel'],
        'relevant_interests': ['Data Analysis', 'Problem Solving', 'Working with Numbers'],
        'education_requirements': 'Bachelor\'s in Statistics, Math, or related field',
        'goals': 'Transform raw data into actionable insights',
        'tools': ['Python', 'Pandas', 'SQL', 'Tableau', 'Power BI', 'Excel'],
        'learning_path': 'Master SQL, statistics, and visualization tools',
        'prerequisites': ['Basic statistics', 'Excel', 'Python basics'],
        'next_steps': ['Analyze a public dataset', 'Create visual dashboards', 'Learn advanced SQL']
    },
    {
        'id': 'data_scientist',
        'title': 'Data Scientist',
        'description': 'Build predictive models and analyze complex data sets.',
        'required_skills': ['Python', 'Machine Learning', 'Statistics', 'Data Wrangling', 'Probability'],
        'relevant_interests': ['Machine Learning', 'Pattern Recognition', 'Predictive Modeling'],
        'education_requirements': 'Master\'s or PhD in Statistics, Math, or related field',
        'goals': 'Develop models that predict outcomes and reveal patterns',
        'tools': ['Python', 'Scikit-learn', 'Pandas', 'Jupyter', 'TensorFlow', 'PyTorch'],
        'learning_path': 'Master statistics, machine learning algorithms, and model deployment',
        'prerequisites': ['Linear algebra', 'Probability', 'Python programming'],
        'next_steps': ['Build a predictive model', 'Participate in Kaggle competitions', 'Deploy a model']
    },
    {
        'id': 'ai_ml_engineer',
        'title': 'AI/ML Engineer',
        'description': 'Design and deploy machine learning models and AI systems.',
        'required_skills': ['Python', 'Machine Learning', 'Deep Learning', 'Statistics', 'Data Modeling'],
        'relevant_interests': ['Artificial Intelligence', 'Machine Learning', 'Innovation'],
        'education_requirements': 'Master\'s or PhD in Computer Science, Math, or related field',
        'goals': 'Build intelligent systems that can learn and reason',
        'tools': ['Python', 'TensorFlow', 'PyTorch', ' scikit-learn', 'Jupyter', 'OpenCV'],
        'learning_path': 'Master ML algorithms, deep learning frameworks, and model deployment',
        'prerequisites': ['Linear algebra', 'Probability', 'Python programming', 'Basic ML'],
        'next_steps': ['Build and train a neural network', 'Deploy a model to production', 'Publish research']
    },
    {
        'id': 'cybersecurity_analyst',
        'title': 'Cybersecurity Analyst',
        'description': 'Protect systems, networks, and data from digital attacks.',
        'required_skills': ['Network Security', 'Python', 'Risk Assessment', 'Cryptography', 'Compliance'],
        'relevant_interests': ['Cybersecurity', 'Problem Solving', 'Protecting Systems'],
        'education_requirements': "Bachelor's in CS, IT, or related field; certifications preferred",
        'goals': 'Safeguard organizational data and infrastructure from threats',
        'tools': ['Wireshark', 'Nmap', 'Burp Suite', 'Kali Linux', 'Python'],
        'learning_path': 'Learn network security, encryption, and threat detection fundamentals',
        'prerequisites': ['Networking fundamentals', 'Operating systems', 'Basic security concepts'],
        'next_steps': ['Earn security certifications (e.g., CEH, CompTIA Security+)', 'Set up a home lab', 'Practice vulnerability scanning']
    },
    {
        'id': 'cloud_engineer',
        'title': 'Cloud Engineer',
        'description': 'Design, deploy, and manage cloud infrastructure and services.',
        'required_skills': ['AWS', 'Azure', 'Docker', 'Kubernetes', 'Linux', 'Networking'],
        'relevant_interests': ['Cloud Infrastructure', 'Scalability', 'Automation'],
        'education_requirements': 'Bachelor\'s in Computer Science or related field; certifications valuable',
        'goals': 'Build reliable, scalable, and cost-effective cloud solutions',
        'tools': ['AWS Console', 'AWS CLI', 'Terraform', 'Kubernetes', 'Docker'],
        'learning_path': 'Learn cloud platforms, infrastructure as code, and container orchestration',
        'prerequisites': ['Linux fundamentals', 'Networking basics', 'Virtualization'],
        'next_steps': ['Earn cloud certifications (e.g., AWS Solutions Architect)', 'Deploy a sample application', 'Automate infrastructure']
    },
    {
        'id': 'database_administrator',
        'title': 'Database Administrator',
        'description': 'Manage and optimize database systems for performance and reliability.',
        'required_skills': ['SQL', 'MongoDB', 'PostgreSQL', 'Performance Tuning', 'Backup & Recovery'],
        'relevant_interests': ['Data Management', 'Problem Solving', 'System Optimization'],
        'education_requirements': "Bachelor's in CS, Information Systems, or related field; certifications valuable",
        'goals': 'Ensure database availability, performance, and data integrity',
        'tools': ['MongoDB Compass', 'pgAdmin', 'MySQL Workbench', 'Bacula'],
        'learning_path': 'Master database design, optimization, and administration',
        'prerequisites': ['SQL fundamentals', 'Database design', 'Operating systems'],
        'next_steps': ['Optimize a slow query', 'Set up backup procedures', 'Earn database certifications']
    },
    {
        'id': 'ui_ux_designer',
        'title': 'UI/UX Designer',
        'description': 'Design user experiences and interfaces for digital products.',
        'required_skills': ['Figma', 'Adobe XD', 'User Research', 'Wireframing', 'Prototyping', 'Typography'],
        'relevant_interests': ['Design', 'User Experience', 'Creativity', 'Visual Communication'],
        'education_requirements': "Bachelor's in Design, Human-Computer Interaction, or related field; portfolio required",
        'goals': 'Create intuitive, accessible, and delightful user experiences',
        'tools': ['Figma', 'Adobe Creative Suite', 'Sketch', 'Principle', 'Marvel'],
        'learning_path': 'Master design thinking, user research, and prototyping tools',
        'prerequisites': ['Design fundamentals', 'User research methods', 'Typography'],
        'next_steps': ['Redesign an existing app', 'Create a design portfolio', 'Conduct user interviews']
    },
    {
        'id': 'business_analyst',
        'title': 'Business Analyst',
        'description': 'Bridge the gap between IT and the business using data analysis.',
        'required_skills': ['SQL', 'Excel', 'Data Visualization', 'Communication', 'Requirements Gathering'],
        'relevant_interests': ['Business', 'Problem Solving', 'Process Improvement'],
        'education_requirements': "Bachelor's in Business, IT, or related field",
        'goals': 'Identify business needs and recommend data-driven solutions',
        'tools': ['SQL', 'Excel', 'Tableau', 'Power BI', 'Jira', 'Confluence'],
        'learning_path': 'Master business process analysis, data visualization, and stakeholder communication',
        'prerequisites': ['Excel', 'Basic data analysis', 'Stakeholder management'],
        'next_steps': ['Analyze a business process', 'Create a SWOT analysis', 'Present findings to stakeholders']
    },
    {
        'id': 'mobile_app_dev',
        'title': 'Mobile App Developer',
        'description': 'Build native or cross-platform mobile applications.',
        'required_skills': ['Swift', 'Kotlin', 'React Native', 'Flutter', 'Mobile UI/UX', 'API Integration'],
        'relevant_interests': ['Mobile Technology', 'User Experience', 'Building Apps'],
        'education_requirements': 'Bachelor\'s in Computer Science or related field; mobile development experience',
        'goals': 'Build performant, user-friendly mobile applications',
        'tools': ['Xcode', 'Android Studio', 'React Native', 'Flutter', 'Figma'],
        'learning_path': 'Learn a mobile platform language and SDK, then build and publish apps',
        'prerequisites': ['Programming fundamentals', 'Mobile UI design', 'API consumption'],
        'next_steps': ['Build and publish a mobile app', 'Learn app store guidelines', 'Optimize performance']
    },
    {
        'id': 'devops_engineer',
        'title': 'DevOps Engineer',
        'description': 'Streamline development and operations through automation and infrastructure.',
        'required_skills': ['Docker', 'Kubernetes', 'CI/CD', 'Linux', 'Python', 'Infrastructure as Code'],
        'relevant_interests': ['Automation', 'Infrastructure', 'Efficiency'],
        'education_requirements': "Bachelor's in CS or related field; certifications valuable",
        'goals': 'Automate deployment pipelines and optimize infrastructure operations',
        'tools': ['Docker', 'Kubernetes', 'Jenkins', 'GitLab CI', 'Terraform', 'Ansible'],
        'learning_path': 'Master containerization, orchestration, and CI/CD pipeline creation',
        'prerequisites': ['Linux fundamentals', 'Docker basics', 'Scripting'],
        'next_steps': ['Set up a CI/CD pipeline', 'Containerize an application', 'Learn infrastructure as code']
    },
    {
        'id': 'network_engineer',
        'title': 'Network Engineer',
        'description': 'Design, implement, and manage computer networks and network infrastructure.',
        'required_skills': ['Network Protocols', 'Cisco', 'Linux', 'Wireshark', 'Routing', 'Switching'],
        'relevant_interests': ['Network Infrastructure', 'Connectivity', 'Hardware'],
        'education_requirements': "Bachelor's in CS, IT, or related field; certifications (CCNA, etc.) valuable",
        'goals': 'Build and maintain reliable, efficient, and secure network infrastructures',
        'tools': ['Cisco Packet Tracer', 'Wireshark', 'GNS3', 'Putty', 'SolarWinds'],
        'learning_path': 'Master network protocols, routing, switching, and network security',
        'prerequisites': ['OSI model', 'TCP/IP', 'Routing fundamentals'],
        'next_steps': ['Earn CCNA certification', 'Set up a home lab', 'Configure a small network']
    }
]


def get_all_careers():
    """Return all career pathways in the dataset."""
    return CAREER_DATASET


def get_career_by_id(career_id):
    """Get a specific career by its ID."""
    for career in CAREER_DATASET:
        if career['id'] == career_id:
            return career
    return None


def search_careers_by_skill(skill):
    """Find careers that require a specific skill."""
    matching = []
    for career in CAREER_DATASET:
        if skill.lower() in [s.lower() for s in career['required_skills']]:
            matching.append(career)
    return matching


def search_careers_by_interest(interest):
    """Find careers that match a specific interest."""
    matching = []
    for career in CAREER_DATASET:
        if interest.lower() in [i.lower() for i in career['relevant_interests']]:
            matching.append(career)
    return matching