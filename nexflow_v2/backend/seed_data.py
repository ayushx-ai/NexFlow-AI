"""Seed data script to populate MongoDB careers collection."""

from backend.extensions import mongo
from backend.models.career_model import get_all_careers, create_career_doc


def seed_careers():
    """Seed the careers collection with sample career data."""
    # Get existing careers to avoid duplicates
    existing = set(c['id'] for c in get_all_careers())

    careers_to_seed = [
        {
            "id": "software_engineer",
            "title": "Software Engineer",
            "description": "Design, develop, and maintain software applications and systems.",
            "required_skills": ["Python", "JavaScript", "Git", "API Design", "Data Structures"],
            "preferred_skills": ["TypeScript", "Docker", "Kubernetes", "AWS"],
            "next_steps": [
                "Build a portfolio of projects",
                "Contribute to open source",
                "Complete coding challenges",
                "Prepare for technical interviews"
            ],
            "salary_range": "$80,000 - $160,000",
            "growth_rate": "22%",
            "education_requirements": "Bachelor's in Computer Science or related field",
            "industry_demand": "High",
        },
        {
            "id": "data_scientist",
            "title": "Data Scientist",
            "description": "Analyze complex data to help organizations make better decisions and predictions.",
            "required_skills": ["Python", "Statistics", "Machine Learning", "Data Visualization", "SQL"],
            "preferred_skills": ["TensorFlow", "PyTorch", "AWS SageMaker", "Tableau"],
            "next_steps": [
                "Complete data science projects",
                "Build a Kaggle portfolio",
                "Take advanced statistics courses",
                "Publish research papers"
            ],
            "salary_range": "$90,000 - $170,000",
            "growth_rate": "36%",
            "education_requirements": "Master's or PhD in Data Science, Statistics, or related field",
            "industry_demand": "Very High",
        },
        {
            "id": "cybersecurity_analyst",
            "title": "Cybersecurity Analyst",
            "description": "Protect organizations' computer systems and networks from cyber threats and attacks.",
            "required_skills": ["Network Security", "Risk Assessment", "Python", "Security Information and Event Management", "Incident Response"],
            "preferred_skills": ["Certified Ethical Hacker (CEH)", "CompTIA Security+", "AWS Security", "Kali Linux"],
            "next_steps": [
                "Obtain cybersecurity certifications",
                "Set up a home lab for practice",
                "Participate in CTF competitions",
                "Build a security portfolio"
            ],
            "salary_range": "$75,000 - $150,000",
            "growth_rate": "35%",
            "education_requirements": "Bachelor's in Cybersecurity, Computer Science, or related field",
            "industry_demand": "Very High",
        },
        {
            "id": "cloud_architect",
            "title": "Cloud Architect",
            "description": "Design and manage cloud infrastructure and solutions for organizations.",
            "required_skills": ["AWS/Azure/GCP", "Network Architecture", "Containerization", "Infrastructure as Code", "Security"],
            "preferred_skills": ["Terraform", "Kubernetes", "Docker", "Python"],
            "next_steps": [
                "Obtain cloud certifications (AWS/Azure/GCP)",
                "Design end-to-end cloud architectures",
                "Build sample cloud deployments",
                "Stay current with cloud innovations"
            ],
            "salary_range": "$110,000 - $180,000",
            "growth_rate": "21%",
            "education_requirements": "Bachelor's in Computer Science or related field + cloud certifications",
            "industry_demand": "High",
        },
        {
            "id": "ui_ux_designer",
            "title": "UI/UX Designer",
            "description": "Design intuitive user interfaces and experiences for digital products.",
            "required_skills": ["Figma", "Adobe XD", "User Research", "Wireframing", "Prototyping", "Design Thinking"],
            "preferred_skills": ["HTML/CSS", "React", "Accessibility Standards", "Design Systems"],
            "next_steps": [
                "Build a design portfolio",
                "Complete UX certification courses",
                "Conduct user testing sessions",
                "Study design systems and patterns"
            ],
            "salary_range": "$65,000 - $130,000",
            "growth_rate": "16%",
            "education_requirements": "Bachelor's in Design, Human-Computer Interaction, or related field",
            "industry_demand": "High",
        },
        {
            "id": "product_manager",
            "title": "Product Manager",
            "description": "Guide the success of a product and lead the cross-functional team responsible for improving it.",
            "required_skills": ["Product Strategy", "Roadmapping", "Data Analysis", "Stakeholder Management", "Agile Methodologies"],
            "preferred_skills": ["SQL", "Jira", "Product Analytics", "UX Writing", "A/B Testing"],
            "next_steps": [
                "Gain experience with product lifecycles",
                "Build a case study portfolio",
                "Learn product management frameworks",
                "Network with product leaders"
            ],
            "salary_range": "$85,000 - $150,000",
            "growth_rate": "18%",
            "education_requirements": "Bachelor's in Business, Computer Science, or related field; MBA preferred",
            "industry_demand": "Medium",
        },
    ]

    # Only seed careers not already in the dataset
    for career in careers_to_seed:
        if career["id"] not in existing:
            doc = create_career_doc(**career)
            mongo.db.careers.insert_one(doc)
            print(f"Seeded career: {career['id']}")

    # Also seed the core dataset careers that may not be in MongoDB yet
    all_careers = get_all_careers()
    for career in all_careers:
        career_id = career.get('id') or career.get('title', '').lower().replace(' ', '_')
        if career_id and career_id not in existing:
            # Convert model format to seed format
            doc = {
                "id": career_id,
                "title": career['title'],
                "description": career['description'],
                "required_skills": career.get('required_skills', []),
                "preferred_skills": career.get('preferred_skills', []),
                "next_steps": career.get('next_steps', []),
                "salary_range": career.get('salary_range', ''),
                "growth_rate": career.get('growth_rate', ''),
                "education_requirements": career.get('education_requirements', ''),
                "industry_demand": career.get('industry_demand', 'Medium'),
            }
            mongo.db.careers.insert_one(doc)
            print(f"Seeded core career: {career_id}")

    print(f"Seed complete - careers in MongoDB and dataset synced")


if __name__ == '__main__':
    seed_careers()