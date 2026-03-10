from models import db, Patient
import random
from datetime import date

def seed_data(app):
    with app.app_context():

        # Don't insert again if data already exists
        if Patient.query.count() > 0:
            return

        diseases = [
            "Diabetes","Heart Disease","Cancer","Asthma","COVID-19",
            "Hypertension","Tuberculosis","Pneumonia","Arthritis","Stroke",
            "Kidney Disease","Liver Disease","Malaria","Dengue","Typhoid",
            "Flu","Migraine","Epilepsy","Depression","Anxiety",
            "Alzheimer","Parkinson","Obesity","Cholesterol","Anemia",
            "Skin Infection","Allergy","Bronchitis","Ulcer","Hepatitis",
            "Thyroid Disorder","Eye Infection","Food Poisoning","Back Pain"
        ]

        genders = ["Male", "Female"]

        for i in range(2500):
            patient = Patient(
                name=f"Patient {i+1}",
                age=random.randint(10, 90),
                gender=random.choice(genders),
                disease=random.choice(diseases),
                admission_date=date(
                    random.randint(2023, 2025),
                    random.randint(1, 12),
                    random.randint(1, 28)
                )
            )

            db.session.add(patient)

        db.session.commit()

        print("✅ 2500 Patients Added Successfully!")