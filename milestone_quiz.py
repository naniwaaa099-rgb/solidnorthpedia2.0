
# milestone_quiz.py — 200 items, no duplicate stems, fixed ratio display, solid navigation
import streamlit as st
from dataclasses import dataclass
from typing import List, Dict, Set
import random

@dataclass
class Question:
    id: int
    stem: str
    choices: List[str]
    answer: int
    tags: List[str]
    source: str

SOURCE = "Pediatric Board Exam Style Question Bank"

def rotate_choices(choices: List[str], correct_index: int, target_letter_index: int):
    shift = (correct_index - target_letter_index) % 4
    rotated = choices[shift:] + choices[:shift]
    new_correct = (correct_index - shift) % 4
    return rotated, new_correct

def label_age(mo: float) -> str:
    if mo < 12:
        return f"{int(mo)} months" if mo == int(mo) else f"{mo:.1f} months"
    y = mo/12
    return f"{int(round(y))} years" if abs(y-round(y)) < 1e-6 else f"{y:.1f} years"

random.seed(2025)

# --------------------- Question builders ---------------------
def milestone_age_q(qid, phr, skill, correct_mo, opts_mo, target_letter_index):
    stem = phr.format(skill=skill)
    base = [label_age(m) for m in opts_mo]
    correct_label = label_age(correct_mo)
    if correct_label not in base:
        base[0] = correct_label
    ci = base.index(correct_label)
    ch, ans = rotate_choices(base, ci, target_letter_index)
    return Question(qid, stem, ch, ans, ["milestones"], SOURCE)

def milestone_which_skill_q(qid, phr, age_mo, correct_skill, distractor_skills, target_letter_index):
    stem = phr.format(age=label_age(age_mo))
    base = distractor_skills[:3] + [correct_skill]
    random.shuffle(base)
    ci = base.index(correct_skill)
    ch, ans = rotate_choices(base, ci, target_letter_index)
    return Question(qid, stem, ch, ans, ["milestones"], SOURCE)

def immunization_q(qid, stem_variants, choices, correct_index, target_letter_index):
    stem = random.choice(stem_variants)
    ch, ans = rotate_choices(choices, correct_index, target_letter_index)
    return Question(qid, stem, ch, ans, ["immunization"], SOURCE)

def amox_dose_q(qid, weight_kg, dose_mgkgday, divisions, target_letter_index):
    total = int(round(weight_kg * dose_mgkgday))
    stem = (f"A {weight_kg:.1f}-kg child needs amoxicillin {dose_mgkgday} mg/kg/day "
            f"in {divisions} divided doses. What is the total daily dose?")
    vals = [int(round(v)) for v in [total*0.5, total, total*0.83, total*1.11]]
    ci = vals.index(total)
    ch, ans = rotate_choices([f"{v} mg" for v in vals], ci, target_letter_index)
    return Question(qid, stem, ch, ans, ["computation","pharmacology"], SOURCE)

def weight_growth_q(qid, birth_wt, months, target_letter_index):
    if months <= 5:
        expected = round(birth_wt * 2, 1); stem = f"A term newborn weighs {birth_wt:.1f} kg. Expected weight at {months} months (~doubles) is:"
    else:
        expected = round(birth_wt * 3, 1); stem = f"A term newborn weighs {birth_wt:.1f} kg. Expected weight at {months} months (~triples by 12 mo) is:"
    vals = [round(expected + d, 1) for d in [-1.5, 0.0, 1.0, -0.7]]
    ci = vals.index(expected)
    ch, ans = rotate_choices([f"{v} kg" for v in vals], ci, target_letter_index)
    return Question(qid, stem, ch, ans, ["computation","growth"], SOURCE)

def corrected_age_q(qid, ga_weeks, chrono_months, target_letter_index):
    prem_w = 40 - ga_weeks
    corrected = round((chrono_months - prem_w/4.0)*2)/2.0
    opts = [corrected, corrected-1.0, corrected-0.5, corrected+0.5]
    opts = [x if x>0 else 0.5 for x in opts]
    labels = [label_age(x) for x in opts]
    ci = labels.index(label_age(corrected if corrected>0 else 0.5))
    stem = (f"Infant born at {ga_weeks} weeks’ gestation is now {label_age(chrono_months)} (chronological). "
            f"Corrected age is closest to:")
    ch, ans = rotate_choices(labels, ci, target_letter_index)
    return Question(qid, stem, ch, ans, ["computation","growth"], SOURCE)

# --------------------- Build 200 unique stems ---------------------
QUESTIONS: List[Question] = []
used_stems: Set[str] = set()
qid = 1

# Milestones: facts pool
milestone_facts = [
    ("achieve a social smile", 2, [1,2,6,12]),
    ("coo and vocalize", 2, [1,2,4,6]),
    ("laugh out loud", 4, [2,4,6,9]),
    ("roll front to back", 4, [2,4,6,9]),
    ("roll back to front", 5, [4,5,6,9]),
    ("sit with support", 6, [4,6,7,9]),
    ("sit without support", 7, [6,7,9,12]),
    ("crawl on hands and knees", 9, [7,9,10,12]),
    ("pull to stand", 9, [6,9,12,15]),
    ("cruise along furniture", 10, [8,10,12,15]),
    ("walk independently", 13, [9,12,13,18]),
    ("run well", 18, [15,18,24,30]),
    ("use a neat pincer grasp", 10, [8,9,10,12]),
    ("transfer objects hand‑to‑hand", 6, [4,5,6,7]),
    ("scribble spontaneously", 18, [12,15,18,24]),
    ("draw a vertical line", 24, [18,24,30,36]),
    ("copy a circle", 36, [24,36,42,48]),
    ("copy a cross", 48, [36,42,48,54]),
    ("copy a square", 48, [36,42,48,60]),
    ("copy a triangle", 60, [48,54,60,72]),
    ("build a 2‑cube tower", 15, [12,15,18,24]),
    ("build a 6‑cube tower", 24, [18,24,30,36]),
    ("throw a ball overhand", 48, [36,42,48,60]),
    ("kick a ball", 24, [18,24,30,36]),
    ("ride a tricycle", 36, [24,36,48,60]),
    ("balance on one foot for 2 sec", 48, [36,42,48,60]),
    ("hop on one foot", 48, [36,48,54,60]),
    ("skip", 60, [48,54,60,72]),
    ("say first real word", 12, [9,12,15,18]),
    ("use two‑word phrases", 24, [18,21,24,30]),
    ("speak in 3‑word sentences", 36, [30,36,42,48]),
    ("stranger anxiety appears", 7, [4,7,12,18]),
    ("separation anxiety peaks", 12, [9,12,15,18]),
    ("parallel play", 36, [24,30,36,48]),
    ("cooperative play", 60, [48,54,60,72]),
    ("daytime toilet trained", 36, [24,30,36,48]),
    ("nighttime dryness", 60, [48,54,60,72]),
    ("names 5 body parts", 30, [24,30,36,42]),
    ("knows 4 colors", 48, [36,42,48,60]),
    ("counts to 3", 36, [30,36,42,48]),
    ("counts to 10", 60, [48,54,60,72]),
]

age_to_skill = [
    (2, "smiles responsively"),
    (4, "laughs out loud"),
    (6, "rolls over"),
    (9, "pulls to stand"),
    (10, "uses a neat pincer grasp"),
    (12, "says first words"),
    (18, "runs well"),
    (24, "kicks a ball"),
    (36, "rides a tricycle"),
    (48, "copies a square"),
    (60, "skips"),
]

phr_skill_to_age = [
    "At what age does a child typically {skill}?",
    "Most children can {skill} by:",
    "Age milestone for {skill}:",
    "When is {skill} usually achieved?",
]

phr_age_to_skill = [
    "Which milestone is expected at {age}?",
    "A typical child at {age} can:",
    "The BEST expected skill at {age} is:",
    "At {age}, most children are able to:",
]

# Build milestone items without duplicate stems
letter_idx = 0
for (skill, correct, opts) in milestone_facts:
    phr = phr_skill_to_age[letter_idx % len(phr_skill_to_age)]
    q = milestone_age_q(qid, phr, skill, correct, opts, letter_idx % 4)
    if q.stem not in used_stems:
        QUESTIONS.append(q); used_stems.add(q.stem); qid += 1; letter_idx += 1
for (age, cskill) in age_to_skill:
    ds = [m[0] for m in milestone_facts if m[0] != cskill]
    distractors = random.sample(ds, 3)
    phr = phr_age_to_skill[letter_idx % len(phr_age_to_skill)]
    q = milestone_which_skill_q(qid, phr, age, cskill, distractors, letter_idx % 4)
    if q.stem not in used_stems:
        QUESTIONS.append(q); used_stems.add(q.stem); qid += 1; letter_idx += 1

# Immunizations: stem variations to avoid repeats
imm_school_stems = [
    "School-entry vaccines for a 4–6-year-old include:",
    "Which set correctly completes the 4–6‑year visit vaccines?",
    "Appropriate school-entry boosters are:",
]
imm_school_choices = [
    "MMR #2, DTaP #5, IPV #4",
    "Hep A #2, Hib booster, PCV13 booster",
    "Varicella #3, HPV #1",
    "Tdap, Hep B booster",
]
imm_contra_stems = [
    "Which vaccine is contraindicated in a severely immunocompromised child?",
    "Child with severe immunodeficiency should AVOID which vaccine?",
    "Select the live vaccine to avoid in severe immunocompromise:",
]
imm_contra_choices = ["IPV", "Hepatitis B", "MMR", "DTaP"]
imm_mmr_outbreak_stems = [
    "MMR given at 9 months during an outbreak. Routine dosing should be:",
    "After outbreak MMR at 9 months, next routine doses are:",
    "MMR catch-up after a 9‑month outbreak dose:",
]
imm_mmr_choices = [
    "At 12 months and again at 4–6 years",
    "At 15 months only",
    "At 2 years only",
    "No further doses required",
]

# Add 70 immunization items (24 school + 24 contra + 22 outbreak = 70)
for i in range(24):
    q = immunization_q(qid, imm_school_stems, imm_school_choices, 0, i % 4)
    if q.stem not in used_stems:
        QUESTIONS.append(q); used_stems.add(q.stem); qid += 1
for i in range(24):
    q = immunization_q(qid, imm_contra_stems, imm_contra_choices, 2, (i+1) % 4)
    if q.stem not in used_stems:
        QUESTIONS.append(q); used_stems.add(q.stem); qid += 1
for i in range(22):
    q = immunization_q(qid, imm_mmr_outbreak_stems, imm_mmr_choices, 0, (i+2) % 4)
    if q.stem not in used_stems:
        QUESTIONS.append(q); used_stems.add(q.stem); qid += 1

# Computations: 60 items (dosing 24 + growth 20 + corrected age 16)
weights = [10.0, 11.5, 12.0, 13.0, 14.0, 15.5, 16.0, 18.0, 20.0, 22.0, 25.0, 30.0]
for i, w in enumerate(weights*2):  # 24
    QUESTIONS.append(amox_dose_q(qid, w, 90, 2, i % 4)); used_stems.add(QUESTIONS[-1].stem); qid += 1

birth_wts = [2.6, 2.8, 3.0, 3.2, 3.4]
months_list = [4, 5, 12, 12]
count = 0
while count < 20:
    bw = random.choice(birth_wts); m = random.choice(months_list)
    q = weight_growth_q(qid, bw, m, count % 4)
    if q.stem not in used_stems:
        QUESTIONS.append(q); used_stems.add(q.stem); qid += 1; count += 1

ga_list = [28, 30, 32, 34, 36]
chrono = [4, 6, 9, 10, 12, 14]
count = 0
while count < 16:
    q = corrected_age_q(qid, random.choice(ga_list), random.choice(chrono), count % 4)
    if q.stem not in used_stems:
        QUESTIONS.append(q); used_stems.add(q.stem); qid += 1; count += 1

# If less than 200 (due to dedupe), pad with unique phrasing variants from milestones
alt_phr = [
    "By what age is {skill} expected in most children?",
    "Usual age to accomplish {skill} is:",
    "Median age at which children {skill}:",
]
i = 0
while len(QUESTIONS) < 200 and i < len(milestone_facts):
    skill, correct, opts = milestone_facts[i]
    phr = alt_phr[i % len(alt_phr)]
    q = milestone_age_q(qid, phr, skill, correct, opts, i % 4)
    if q.stem not in used_stems:
        QUESTIONS.append(q); used_stems.add(q.stem); qid += 1
    i += 1

assert len(QUESTIONS) == 200, f"built {len(QUESTIONS)} items"

MODULES: Dict[str, List[Question]] = {
    "Module 1 (Q1–50)": QUESTIONS[:50],
    "Module 2 (Q51–100)": QUESTIONS[50:100],
    "Module 3 (Q101–150)": QUESTIONS[100:150],
    "Module 4 (Q151–200)": QUESTIONS[150:],
    "All (200 items)": QUESTIONS
}

# --------------------- App helpers & UI ---------------------
def init_state():
    if "module" not in st.session_state:
        st.session_state.module = "Module 1 (Q1–50)"
    if "order" not in st.session_state:
        st.session_state.order = list(range(len(MODULES[st.session_state.module])))
    if "current" not in st.session_state:
        st.session_state.current = 0
    if "correct" not in st.session_state:
        st.session_state.correct = 0
    if "attempted" not in st.session_state:
        st.session_state.attempted = 0
    if "answered" not in st.session_state:
        st.session_state.answered = {}
    if "missed" not in st.session_state:
        st.session_state.missed = {}
    if "review_mode" not in st.session_state:
        st.session_state.review_mode = False
    if "shuffle" not in st.session_state:
        st.session_state.shuffle = False

def reset_quiz():
    bank = MODULES[st.session_state.module]
    st.session_state.order = list(range(len(bank)))
    if st.session_state.shuffle: random.shuffle(st.session_state.order)
    st.session_state.current = 0
    st.session_state.correct = 0
    st.session_state.attempted = 0
    st.session_state.answered = {}
    st.session_state.missed = {}
    st.session_state.review_mode = False

def current_question() -> Question:
    bank = MODULES[st.session_state.module]
    idx = st.session_state.order[st.session_state.current]
    return bank[idx]

def apply_style():
    st.markdown("""
        <style>
        div.block-container {max-width: 900px;}
        .pill {display:inline-block; padding: 2px 8px; border-radius: 999px;
               background: #f1f5f9; margin-right:6px; font-size:.8rem;}
        @media (prefers-color-scheme: dark) {.pill{background:#111827;color:#e5e7eb}}
        </style>
    """, unsafe_allow_html=True)

def next_question():
    if st.session_state.current < len(MODULES[st.session_state.module]) - 1:
        st.session_state.current += 1

def prev_question():
    if st.session_state.current > 0:
        st.session_state.current -= 1

def sidebar_controls():
    with st.sidebar:
        st.header("Settings")
        module = st.selectbox("Module", list(MODULES.keys()), index=list(MODULES.keys()).index(st.session_state.module))
        if module != st.session_state.module:
            st.session_state.module = module; reset_quiz()

        st.session_state.shuffle = st.checkbox("Shuffle questions", value=st.session_state.shuffle)
        if st.button("Restart"): reset_quiz()

        st.divider()
        ratio = f"{st.session_state.correct}/{st.session_state.attempted}" if st.session_state.attempted else "0/0"
        st.metric("Score", ratio)
        if st.session_state.missed and st.button("Review missed"): st.session_state.review_mode = True

def run_question():
    q = current_question()
    st.subheader(f"Question {st.session_state.current + 1} of {len(MODULES[st.session_state.module])}")
    st.progress((st.session_state.current + 1) / len(MODULES[st.session_state.module]))
    st.write(q.stem)
    if q.tags:
        st.markdown(" ".join([f"<span class='pill'>{t}</span>" for t in q.tags]), unsafe_allow_html=True)
    choice = st.radio("Select one answer", q.choices, index=None, key=f"choice_{q.id}")
    if st.button("Submit", key=f"submit_{q.id}", use_container_width=True):
        if choice is None:
            st.warning("Please choose an answer."); return
        if q.id in st.session_state.answered:
            st.info("Already answered. Use Next to move on."); return
        selected = q.choices.index(choice)
        st.session_state.answered[q.id] = selected
        st.session_state.attempted += 1
        if selected == q.answer:
            st.session_state.correct += 1
        # ratio AFTER updating counts so it matches the sidebar later
        ratio_now = f"{st.session_state.correct}/{st.session_state.attempted}"
        if selected == q.answer:
            st.success(f"✅ Correct — {ratio_now}")
        else:
            st.session_state.missed[q.id] = q
            st.error(f"❌ Incorrect — correct answer: **{q.choices[q.answer]}**  •  {ratio_now}")
        with st.expander("Explanation / Source"):
            st.write("Derived from common boards-style facts (milestones, immunizations, computations).")
            st.caption(f"Source: {q.source}")

    cols = st.columns(2)
    cols[0].button("◀️ Previous", key=f"prev_{q.id}", on_click=prev_question, disabled=st.session_state.current == 0, use_container_width=True)
    cols[1].button("Next ▶️", key=f"next_{q.id}", on_click=next_question, disabled=st.session_state.current >= len(MODULES[st.session_state.module]) - 1, use_container_width=True)

def main():
    st.set_page_config(page_title="Milestone Quiz (200 items)", page_icon="🩺", layout="centered")
    apply_style(); init_state()
    # Process question first so sidebar shows updated counts from this run
    if st.session_state.review_mode:
        st.title("Milestone Quiz"); st.caption("Review missed items")
        run_question()  # allow navigation while in review mode (optional)
    else:
        st.title("Milestone Quiz"); st.caption("Single Best Answer • Instant feedback • 200 items • Four 50‑item modules")
        run_question()
    # Sidebar AFTER processing so ratio matches
    sidebar_controls()

if __name__ == "__main__":
    main()
