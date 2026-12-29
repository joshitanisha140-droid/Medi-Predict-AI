"""Static medical knowledge shown with each prediction (educational only)."""

DISEASE_INFO = {
    "Common Cold": {
        "emoji": "🤧", "specialist": "General Physician", "severity": "Low",
        "description": "A mild viral infection of the nose and throat.",
        "precautions": ["Rest and drink warm fluids", "Gargle with warm salt water",
                        "Use steam inhalation", "Wash hands frequently"]},
    "Influenza (Flu)": {
        "emoji": "🤒", "specialist": "General Physician", "severity": "Moderate",
        "description": "A contagious viral respiratory illness with sudden fever and body aches.",
        "precautions": ["Rest and stay hydrated", "Isolate to avoid spreading", "Take fever reducers if advised",
                        "Consult a doctor if symptoms worsen"]},
    "COVID-19": {
        "emoji": "😷", "specialist": "Pulmonologist / General Physician", "severity": "Moderate to High",
        "description": "A viral respiratory infection caused by SARS-CoV-2.",
        "precautions": ["Take an RT-PCR / antigen test", "Isolate from others", "Monitor oxygen level",
                        "Seek urgent care if breathing is difficult"]},
    "Dengue": {
        "emoji": "🦟", "specialist": "General Physician / Infectious Disease", "severity": "High",
        "description": "A mosquito-borne viral fever causing severe joint pain and low platelets.",
        "precautions": ["Get a blood test (NS1 / platelet count)", "Drink plenty of fluids",
                        "Avoid aspirin / ibuprofen", "Use mosquito nets and repellents"]},
    "Malaria": {
        "emoji": "🦟", "specialist": "Infectious Disease Specialist", "severity": "High",
        "description": "A parasitic infection spread by Anopheles mosquitoes, with cyclic fever and chills.",
        "precautions": ["Get a malaria parasite blood test", "Start prescribed anti-malarials",
                        "Use mosquito nets", "Avoid stagnant water around home"]},
    "Typhoid": {
        "emoji": "🦠", "specialist": "General Physician / Gastroenterologist", "severity": "High",
        "description": "A bacterial infection (Salmonella Typhi) spread through contaminated food and water.",
        "precautions": ["Get a Widal / blood culture test", "Drink boiled or filtered water",
                        "Eat freshly cooked food", "Complete the full antibiotic course"]},
    "Pneumonia": {
        "emoji": "🫁", "specialist": "Pulmonologist", "severity": "High",
        "description": "An infection that inflames the air sacs of the lungs.",
        "precautions": ["Get a chest X-ray", "Consult a doctor promptly", "Rest and drink fluids",
                        "Do not skip prescribed antibiotics"]},
    "Gastroenteritis": {
        "emoji": "🤢", "specialist": "Gastroenterologist", "severity": "Moderate",
        "description": "Inflammation of the stomach and intestines, usually from infection or food poisoning.",
        "precautions": ["Drink ORS to avoid dehydration", "Eat light food (banana, rice, toast)",
                        "Avoid dairy and spicy food", "See a doctor if vomiting persists"]},
    "Migraine": {
        "emoji": "🤕", "specialist": "Neurologist", "severity": "Moderate",
        "description": "A neurological condition causing intense, throbbing headaches with light sensitivity.",
        "precautions": ["Rest in a dark, quiet room", "Stay hydrated", "Track and avoid triggers",
                        "Consult a neurologist if frequent"]},
    "Diabetes": {
        "emoji": "🩸", "specialist": "Endocrinologist / Diabetologist", "severity": "High (chronic)",
        "description": "A chronic condition where blood sugar levels stay too high.",
        "precautions": ["Get fasting & HbA1c blood tests", "Reduce sugar and refined carbs",
                        "Exercise regularly", "Follow up with an endocrinologist"]},
    "Hypertension": {
        "emoji": "❤️", "specialist": "Cardiologist", "severity": "High (chronic)",
        "description": "Persistently high blood pressure that strains the heart and arteries.",
        "precautions": ["Measure blood pressure regularly", "Cut down on salt",
                        "Exercise and manage stress", "Consult a cardiologist"]},
    "Allergic Rhinitis": {
        "emoji": "🌸", "specialist": "ENT / Allergist", "severity": "Low",
        "description": "An allergic reaction to dust, pollen or pets causing sneezing and itchy eyes.",
        "precautions": ["Avoid known allergens", "Keep rooms dust-free", "Use a mask outdoors",
                        "Antihistamines only as advised by a doctor"]},
}

EMERGENCY_SYMPTOMS = {"chest_pain", "shortness_of_breath"}
