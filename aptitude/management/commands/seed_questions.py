"""
Management command to seed aptitude questions from various career fields.
Run: python manage.py seed_questions
"""
from django.core.management.base import BaseCommand
from aptitude.models import AptitudeCategory, Question


CATEGORIES = [
    # pk=7 onwards (1-6 already exist)
    {"name": "Medical & Healthcare",      "description": "Biology, human body, medicine and healthcare knowledge", "weight": 1.1},
    {"name": "Commerce & Finance",        "description": "Business, economics, accounting and finance fundamentals", "weight": 1.0},
    {"name": "Arts & Humanities",         "description": "Literature, history, social sciences and creative thinking", "weight": 0.9},
    {"name": "Science & Environment",     "description": "Physics, chemistry, biology and environmental science", "weight": 1.0},
    {"name": "Engineering & Technology",  "description": "Mechanical, civil, electrical engineering concepts", "weight": 1.1},
    {"name": "Law & Governance",          "description": "Indian constitution, legal basics and civic awareness", "weight": 0.9},
]

# Questions keyed by category name
QUESTIONS = {
    "Medical & Healthcare": [
        {
            "text": "The human heart has how many chambers?",
            "option_a": "2", "option_b": "3", "option_c": "4", "option_d": "6",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "Which blood group is known as the universal donor?",
            "option_a": "A+", "option_b": "B+", "option_c": "AB+", "option_d": "O-",
            "correct_option": "D", "difficulty": "EASY",
        },
        {
            "text": "Which organ produces insulin in the human body?",
            "option_a": "Liver", "option_b": "Kidney", "option_c": "Pancreas", "option_d": "Spleen",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "MBBS entrance exam in India is conducted as:",
            "option_a": "JEE", "option_b": "NEET", "option_c": "GATE", "option_d": "CLAT",
            "correct_option": "B", "difficulty": "EASY",
        },
        {
            "text": "Which vitamin is produced by the human body when exposed to sunlight?",
            "option_a": "Vitamin A", "option_b": "Vitamin B12", "option_c": "Vitamin C", "option_d": "Vitamin D",
            "correct_option": "D", "difficulty": "EASY",
        },
        {
            "text": "The study of the heart and its diseases is called:",
            "option_a": "Nephrology", "option_b": "Cardiology", "option_c": "Oncology", "option_d": "Neurology",
            "correct_option": "B", "difficulty": "EASY",
        },
        {
            "text": "Which part of the brain controls balance and coordination?",
            "option_a": "Cerebrum", "option_b": "Medulla", "option_c": "Cerebellum", "option_d": "Thalamus",
            "correct_option": "C", "difficulty": "MEDIUM",
        },
        {
            "text": "Normal human body temperature in Fahrenheit is approximately:",
            "option_a": "96.8°F", "option_b": "98.6°F", "option_c": "100.4°F", "option_d": "97.2°F",
            "correct_option": "B", "difficulty": "EASY",
        },
        {
            "text": "Which medical imaging technique uses magnetic fields and radio waves?",
            "option_a": "X-Ray", "option_b": "CT Scan", "option_c": "MRI", "option_d": "Ultrasound",
            "correct_option": "C", "difficulty": "MEDIUM",
        },
        {
            "text": "Hippocrates is known as the father of:",
            "option_a": "Surgery", "option_b": "Genetics", "option_c": "Medicine", "option_d": "Pharmacy",
            "correct_option": "C", "difficulty": "EASY",
        },
    ],

    "Commerce & Finance": [
        {
            "text": "What does GST stand for in the Indian taxation system?",
            "option_a": "General Sales Tax", "option_b": "Goods and Services Tax",
            "option_c": "Government Services Tax", "option_d": "Gross State Tax",
            "correct_option": "B", "difficulty": "EASY",
        },
        {
            "text": "Which financial statement shows a company's revenue and expenses?",
            "option_a": "Balance Sheet", "option_b": "Cash Flow Statement",
            "option_c": "Income Statement", "option_d": "Trial Balance",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "The Reserve Bank of India (RBI) is the country's:",
            "option_a": "Commercial Bank", "option_b": "Investment Bank",
            "option_c": "Central Bank", "option_d": "Cooperative Bank",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "Debit means an increase in which type of account?",
            "option_a": "Liability", "option_b": "Revenue", "option_c": "Asset", "option_d": "Capital",
            "correct_option": "C", "difficulty": "MEDIUM",
        },
        {
            "text": "The CA (Chartered Accountant) exam in India is conducted by:",
            "option_a": "SEBI", "option_b": "ICAI", "option_c": "RBI", "option_d": "MCA",
            "correct_option": "B", "difficulty": "MEDIUM",
        },
        {
            "text": "Which of the following is NOT a money market instrument?",
            "option_a": "Treasury Bills", "option_b": "Commercial Paper",
            "option_c": "Equity Shares", "option_d": "Certificate of Deposit",
            "correct_option": "C", "difficulty": "MEDIUM",
        },
        {
            "text": "Inflation means:",
            "option_a": "Rise in the value of money", "option_b": "Fall in general price levels",
            "option_c": "Rise in general price levels", "option_d": "Decrease in money supply",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "Which index tracks the performance of top 50 companies on NSE?",
            "option_a": "SENSEX", "option_b": "NIFTY 50", "option_c": "BSE 100", "option_d": "MIDCAP",
            "correct_option": "B", "difficulty": "EASY",
        },
    ],

    "Arts & Humanities": [
        {
            "text": "Who wrote the Indian national anthem 'Jana Gana Mana'?",
            "option_a": "Bankim Chandra Chatterjee", "option_b": "Rabindranath Tagore",
            "option_c": "Sarojini Naidu", "option_d": "Subramanya Bharati",
            "correct_option": "B", "difficulty": "EASY",
        },
        {
            "text": "The Ajanta Caves are famous for their ancient:",
            "option_a": "Stone carvings", "option_b": "Buddhist paintings",
            "option_c": "Hindu temples", "option_d": "Jain sculptures",
            "correct_option": "B", "difficulty": "MEDIUM",
        },
        {
            "text": "Which literary device involves using a story within a story?",
            "option_a": "Metaphor", "option_b": "Irony", "option_c": "Frame narrative", "option_d": "Alliteration",
            "correct_option": "C", "difficulty": "HARD",
        },
        {
            "text": "The study of flags is known as:",
            "option_a": "Heraldry", "option_b": "Vexillology", "option_c": "Numismatics", "option_d": "Philately",
            "correct_option": "B", "difficulty": "HARD",
        },
        {
            "text": "Kathakali is a classical dance form from which Indian state?",
            "option_a": "Tamil Nadu", "option_b": "Odisha", "option_c": "Kerala", "option_d": "Andhra Pradesh",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "The Renaissance period originated in which country?",
            "option_a": "France", "option_b": "England", "option_c": "Greece", "option_d": "Italy",
            "correct_option": "D", "difficulty": "MEDIUM",
        },
        {
            "text": "Which of the following is a social science?",
            "option_a": "Chemistry", "option_b": "Sociology", "option_c": "Physics", "option_d": "Biology",
            "correct_option": "B", "difficulty": "EASY",
        },
        {
            "text": "NID (National Institute of Design) primarily focuses on:",
            "option_a": "Medical research", "option_b": "Engineering", "option_c": "Design education", "option_d": "Legal studies",
            "correct_option": "C", "difficulty": "EASY",
        },
    ],

    "Science & Environment": [
        {
            "text": "What is the chemical symbol for Gold?",
            "option_a": "Go", "option_b": "Gd", "option_c": "Au", "option_d": "Ag",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "Which gas is most abundant in Earth's atmosphere?",
            "option_a": "Oxygen", "option_b": "Carbon Dioxide", "option_c": "Hydrogen", "option_d": "Nitrogen",
            "correct_option": "D", "difficulty": "EASY",
        },
        {
            "text": "Newton's second law of motion states that Force equals:",
            "option_a": "Mass / Acceleration", "option_b": "Mass x Velocity",
            "option_c": "Mass x Acceleration", "option_d": "Momentum / Time",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "The pH of pure water is:",
            "option_a": "0", "option_b": "7", "option_c": "10", "option_d": "14",
            "correct_option": "B", "difficulty": "EASY",
        },
        {
            "text": "Photosynthesis in plants primarily occurs in which organelle?",
            "option_a": "Mitochondria", "option_b": "Nucleus", "option_c": "Chloroplast", "option_d": "Ribosome",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "Which layer of the atmosphere protects Earth from UV radiation?",
            "option_a": "Troposphere", "option_b": "Stratosphere (Ozone)", "option_c": "Mesosphere", "option_d": "Thermosphere",
            "correct_option": "B", "difficulty": "MEDIUM",
        },
        {
            "text": "The unit of electric current is:",
            "option_a": "Volt", "option_b": "Watt", "option_c": "Ohm", "option_d": "Ampere",
            "correct_option": "D", "difficulty": "EASY",
        },
        {
            "text": "Which type of energy does a moving object possess?",
            "option_a": "Potential energy", "option_b": "Kinetic energy", "option_c": "Thermal energy", "option_d": "Chemical energy",
            "correct_option": "B", "difficulty": "EASY",
        },
    ],

    "Engineering & Technology": [
        {
            "text": "Which law states that current through a conductor is proportional to voltage?",
            "option_a": "Faraday's Law", "option_b": "Newton's Law", "option_c": "Ohm's Law", "option_d": "Kirchhoff's Law",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "In civil engineering, RCC stands for:",
            "option_a": "Reinforced Concrete Construction", "option_b": "Reinforced Cement Concrete",
            "option_c": "Rigid Cement Construction", "option_d": "Rapid Concrete Composite",
            "correct_option": "B", "difficulty": "MEDIUM",
        },
        {
            "text": "Which engineering entrance exam is most prominent in India?",
            "option_a": "NEET", "option_b": "CAT", "option_c": "JEE", "option_d": "CLAT",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "In mechanical engineering, thermodynamics deals with:",
            "option_a": "Fluid mechanics", "option_b": "Heat and energy transfer", "option_c": "Material strength", "option_d": "Machine design",
            "correct_option": "B", "difficulty": "EASY",
        },
        {
            "text": "CAD in engineering stands for:",
            "option_a": "Computer Aided Design", "option_b": "Computer Automated Drawing",
            "option_c": "Central Automated Design", "option_d": "Computer Aided Drafting only",
            "correct_option": "A", "difficulty": "EASY",
        },
        {
            "text": "The property of a material to resist deformation under load is called:",
            "option_a": "Ductility", "option_b": "Malleability", "option_c": "Stiffness", "option_d": "Toughness",
            "correct_option": "C", "difficulty": "MEDIUM",
        },
        {
            "text": "Which type of bridge uses cables as the primary load-bearing element?",
            "option_a": "Arch bridge", "option_b": "Truss bridge", "option_c": "Suspension bridge", "option_d": "Beam bridge",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "In electrical engineering, a transformer is used to:",
            "option_a": "Convert AC to DC", "option_b": "Store electrical energy",
            "option_c": "Step up or step down AC voltage", "option_d": "Measure current",
            "correct_option": "C", "difficulty": "EASY",
        },
    ],

    "Law & Governance": [
        {
            "text": "The Constitution of India came into effect on:",
            "option_a": "15 August 1947", "option_b": "26 January 1950",
            "option_c": "26 November 1949", "option_d": "2 October 1948",
            "correct_option": "B", "difficulty": "EASY",
        },
        {
            "text": "Which Article of the Indian Constitution abolishes untouchability?",
            "option_a": "Article 14", "option_b": "Article 17", "option_c": "Article 19", "option_d": "Article 21",
            "correct_option": "B", "difficulty": "MEDIUM",
        },
        {
            "text": "The law entrance exam for National Law Universities in India is:",
            "option_a": "JEE", "option_b": "UPSC", "option_c": "CLAT", "option_d": "LSAT",
            "correct_option": "C", "difficulty": "EASY",
        },
        {
            "text": "Habeas Corpus is a legal writ that protects against:",
            "option_a": "Unlawful detention", "option_b": "Property disputes",
            "option_c": "Contract breaches", "option_d": "Criminal fines",
            "correct_option": "A", "difficulty": "MEDIUM",
        },
        {
            "text": "The Supreme Court of India is located in:",
            "option_a": "Mumbai", "option_b": "Kolkata", "option_c": "Chennai", "option_d": "New Delhi",
            "correct_option": "D", "difficulty": "EASY",
        },
        {
            "text": "A PIL (Public Interest Litigation) can be filed by:",
            "option_a": "Only lawyers", "option_b": "Any citizen", "option_c": "Only affected parties", "option_d": "Only government",
            "correct_option": "B", "difficulty": "MEDIUM",
        },
        {
            "text": "The Indian Penal Code (IPC) was enacted in the year:",
            "option_a": "1947", "option_b": "1950", "option_c": "1860", "option_d": "1935",
            "correct_option": "C", "difficulty": "MEDIUM",
        },
        {
            "text": "Which body is responsible for conducting UPSC Civil Services Examination?",
            "option_a": "State Public Service Commission", "option_b": "Ministry of Personnel",
            "option_c": "Union Public Service Commission", "option_d": "Cabinet Secretariat",
            "correct_option": "C", "difficulty": "EASY",
        },
    ],
}


class Command(BaseCommand):
    help = "Seed aptitude questions from multiple career fields (Medical, Commerce, Arts, Science, Engineering, Law)"

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete all existing questions from the new categories before seeding",
        )

    def handle(self, *args, **options):
        created_cats = 0
        created_qs = 0
        skipped_qs = 0

        for cat_data in CATEGORIES:
            cat, cat_created = AptitudeCategory.objects.get_or_create(
                name=cat_data["name"],
                defaults={
                    "description": cat_data["description"],
                    "weight": cat_data["weight"],
                    "is_active": True,
                },
            )
            if cat_created:
                created_cats += 1
                self.stdout.write(f"  + Category created: {cat.name}")
            else:
                self.stdout.write(f"  ~ Category exists:  {cat.name}")

            if options["reset"]:
                deleted, _ = cat.questions.all().delete()
                self.stdout.write(self.style.WARNING(f"    Deleted {deleted} existing questions."))

            for q_data in QUESTIONS.get(cat_data["name"], []):
                _, q_created = Question.objects.get_or_create(
                    category=cat,
                    text=q_data["text"],
                    defaults={
                        "option_a": q_data["option_a"],
                        "option_b": q_data["option_b"],
                        "option_c": q_data["option_c"],
                        "option_d": q_data["option_d"],
                        "correct_option": q_data["correct_option"],
                        "difficulty": q_data["difficulty"],
                        "is_active": True,
                    },
                )
                if q_created:
                    created_qs += 1
                else:
                    skipped_qs += 1

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(
            f"Done! Categories created: {created_cats} | "
            f"Questions added: {created_qs} | Already existed (skipped): {skipped_qs}"
        ))
        total = Question.objects.filter(is_active=True).count()
        self.stdout.write(self.style.SUCCESS(f"Total active questions in DB: {total}"))
