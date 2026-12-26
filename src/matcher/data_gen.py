import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from faker import Faker

# Configuration


DEFAULT_SEED = 42
REFERENCE_DATE = datetime(2026, 12, 23, tzinfo=timezone.utc)

CITIES = [
    "Lahore",
    "Islamabad",
    "Karachi",
    "Peshawar",
    "Quetta",
    "Skardu",
    "Gilgit",
    "Rawalpindi",
    "Faisalabad",
]

SKILLS = [
    "Python",
    "JavaScript",
    "Java",
    "C++",
    "React",
    "Node.js",
    "NodeJS",
    "FastAPI",
    "Django",
    "Flask",
    "SQL",
    "MySQL",
    "MongoDB",
    "Machine Learning",
    "Deep Learning",
    "NLP",
    "TensorFlow",
    "PyTorch",
    "Git",
    "Docker",
    "HTML",
    "CSS",
    "Pandas",
    "NumPy",
    "LangChain",
]

JOB_TITLES = [
    "Python Developer",
    "AI Engineer",
    "Machine Learning Engineer",
    "Data Analyst",
    "Backend Developer",
    "Frontend Developer",
    "Full Stack Developer",
    "Software Engineer",
    "NLP Engineer",
    "Data Scientist",
]

SKILL_ALIASES = {
    "Python": ["Python", "python", " python "],
    "JavaScript": ["JavaScript", "javascript", "JS"],
    "Node.js": ["Node.js", "NodeJS", "node.js"],
    "Machine Learning": ["Machine Learning", "machine learning", "ML"],
    "Deep Learning": ["Deep Learning", "deep learning", "DL"],
    "NLP": ["NLP", "nlp", "Natural Language Processing"],
    "FastAPI": ["FastAPI", "fastapi", "Fast API"],
    "MySQL": ["MySQL", "mysql", "My SQL"],
}


# Helper functions

def random_datetime(rng, start, end):
    """Generate a random UTC datetime within a date range."""

    total_seconds = int((end - start).total_seconds())

    offset = rng.randint(0, total_seconds)

    result = start + timedelta(seconds=offset)

    return result.isoformat().replace("+00:00", "Z")


def generate_raw_skills(rng, count):
    """Generate skills with realistic casing and alias variations."""

    selected = rng.sample(SKILLS, k=min(count, len(SKILLS)))

    raw_skills = []

    for skill in selected:
        variations = SKILL_ALIASES.get(skill, [skill])

        raw_skills.append(rng.choice(variations))

    return raw_skills


def write_jsonl(records, filepath):
    """Write records in deterministic JSONL format."""

    filepath.parent.mkdir(parents=True, exist_ok=True)

    with filepath.open("w", encoding="utf-8", newline="\n") as file:
        for record in records:
            line = json.dumps(
                record,
                sort_keys=True,
                ensure_ascii=False,
                separators=(",", ":"),
            )
            file.write(line + "\n")


# Candidate generator

def generate_candidates(rng, fake):
    candidates = []

    for i in range(1, 301):

        # Include fresh graduates and experienced professionals.
        if rng.random() < 0.25:
            years_exp = rng.choice([0, 0, 0, 1])
        else:
            years_exp = rng.randint(1, 12)

        # Some candidates have sparse skill profiles.
        if rng.random() < 0.15:
            skill_count = rng.randint(1, 2)
        else:
            skill_count = rng.randint(3, 8)

        raw_skills = generate_raw_skills(rng, skill_count)

        resume_text = (
            f"{fake.name()} is a software professional "
            f"with {years_exp} years of experience. "
            f"Skills include {', '.join(raw_skills)}. "
            f"Interested in technology and software development."
        )

        candidates.append({
            "candidate_id": f"CAND-{i:04d}",
            "city": rng.choice(CITIES),
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text,
        })

    return candidates


# Job generator

def generate_jobs(rng):
    jobs = []

    start_date = REFERENCE_DATE - timedelta(days=180)

    for i in range(1, 61):

        required_count = rng.randint(2, 5)
        preferred_count = rng.randint(1, 3)

        required_skills = rng.sample(SKILLS, required_count)

        available_preferred = [
            skill for skill in SKILLS
            if skill not in required_skills
        ]

        preferred_skills = rng.sample(
            available_preferred,
            preferred_count,
        )

        jobs.append({
            "job_id": f"JOB-{i:04d}",
            "title": rng.choice(JOB_TITLES),
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "created_at": random_datetime(
                rng,
                start_date,
                REFERENCE_DATE,
            ),
        })

    return jobs


# Application outcome generator

def generate_applications(rng, candidates, jobs):

    applications = []

    start_date = REFERENCE_DATE - timedelta(days=180)

    # Create all possible candidate-job pairs.
    all_pairs = [
        (candidate, job)
        for candidate in candidates
        for job in jobs
    ]

    # Select exactly 1,200 unique application pairs.
    selected_pairs = rng.sample(all_pairs, 1200)

    for i, (candidate, job) in enumerate(selected_pairs, start=1):

        candidate_skills = {
            skill.strip().lower()
            for skill in candidate["raw_skills"]
        }

        required_skills = {
            skill.strip().lower()
            for skill in job["required_skills"]
        }

        preferred_skills = {
            skill.strip().lower()
            for skill in job["preferred_skills"]
        }

        required_match = len(
            candidate_skills.intersection(required_skills)
        )

        preferred_match = len(
            candidate_skills.intersection(preferred_skills)
        )

        # Simple synthetic shortlist probability.
        score = (
            0.15
            + 0.65 * required_match / len(required_skills)
            + 0.10 * preferred_match / len(preferred_skills)
            + min(candidate["years_exp"], 10) * 0.01
        )

        # Add noise to simulate real recruitment decisions.
        probability = min(0.95, max(0.05, score))

        shortlisted = int(rng.random() < probability)

        job_created = datetime.fromisoformat(
            job["created_at"].replace("Z", "+00:00")
        )

        application_start = max(start_date, job_created)

        applications.append({
            "candidate_id": candidate["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": random_datetime(
                rng,
                application_start,
                REFERENCE_DATE,
            ),
            "shortlisted": shortlisted,
        })

    return applications


# Main dataset generation function

def generate_dataset(output_dir="data/synthetic", seed=DEFAULT_SEED):

    rng = random.Random(seed)

    fake = Faker()
    fake.seed_instance(seed)

    output_path = Path(output_dir)

    candidates = generate_candidates(rng, fake)
    jobs = generate_jobs(rng)
    applications = generate_applications(rng, candidates, jobs)

    write_jsonl(
        candidates,
        output_path / "candidates.jsonl",
    )

    write_jsonl(
        jobs,
        output_path / "jobs.jsonl",
    )

    write_jsonl(
        applications,
        output_path / "applications.jsonl",
    )

    print("Synthetic datasets generated successfully!")
    print(f"Candidates: {len(candidates)}")
    print(f"Jobs: {len(jobs)}")
    print(f"Applications: {len(applications)}")
    print(f"Output directory: {output_path.resolve()}")


# CLI entry point

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Generate synthetic Resume Matcher datasets."
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
        help="Random seed (default: 42)",
    )

    parser.add_argument(
        "--output",
        default="data/synthetic",
        help="Output directory",
    )

    args = parser.parse_args()

    generate_dataset(
        output_dir=args.output,
        seed=args.seed,
    )
