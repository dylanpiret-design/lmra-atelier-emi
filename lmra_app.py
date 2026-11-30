import streamlit as st
import pandas as pd
import random
from datetime import datetime
from fpdf import FPDF

# ==============================================================================
# CONFIGURATION DE LA PAGE
# ==============================================================================
st.set_page_config(
    page_title="Entraînement Sécurité VOLTA - Atelier EMI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

CODE_PIN_PROF = "1234"  # <-- Modifiez votre code secret professeur ici
SPREADSHEET_ID = "17rnEFtNb-pNBKNJL7ffLsh8Yk-OQrYwXEEQ-L_bNt74"
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit"

COLONNES_ENTRAINEMENT = [
    "ID_LMRA", "Date_Heure", "Email_Eleve", "Classe", "Poste_Exercice",
    "Resume_LMRA", "Statut", "Commentaire_Prof"
]

COLONNES_REGLES_OR = [
    "ID_EX", "Date_Heure", "Email_Eleve", "Classe", "Score",
    "Resultat", "Ordre_Propose", "Erreurs_Detail"
]

# ==============================================================================
# DONNÉES & VISUELS SVG DES 8 RÈGLES D'OR (MODÈLE VOLTA)
# ==============================================================================
REGLES_OR_VOLTA = [
    {
        "num": 1,
        "titre": "Préparer soigneusement les travaux",
        "justification": "Avant toute coupure, il faut analyser les plans/schémas, identifier le circuit exact à consigner, prévoir les EPI adaptés, l'outillage isolé et obtenir l'autorisation de travail (dossier OUT).",
        "svg": """<svg viewBox="0 0 80 80" width="64" height="64">
            <rect x="4" y="4" width="72" height="72" rx="10" fill="#ffffff"/>
            <rect x="10" y="8" width="8" height="28" fill="#d32f2f"/>
            <rect x="10" y="36" width="8" height="36" fill="#2e7d32"/>
            <rect x="30" y="14" width="32" height="44" rx="2" fill="#ffffff" stroke="#111" stroke-width="2.5"/>
            <text x="46" y="29" font-family="Arial" font-size="11" font-weight="bold" text-anchor="middle" fill="#111">O</text>
            <text x="46" y="41" font-family="Arial" font-size="11" font-weight="bold" text-anchor="middle" fill="#111">U</text>
            <text x="46" y="53" font-family="Arial" font-size="11" font-weight="bold" text-anchor="middle" fill="#111">T</text>
            <path d="M22 48 L30 42 L30 56 L22 62 Z" fill="#f5c6a5" stroke="#111" stroke-width="1.5"/>
        </svg>"""
    },
    {
        "num": 2,
        "titre": "Séparer l'installation électrique",
        "justification": "Ouvrir l'organe de séparation (sectionneur, interrupteur-sectionneur ou disjoncteur débrochable) sur tous les conducteurs actifs afin d'isoler physiquement l'installation de toute source d'énergie.",
        "svg": """<svg viewBox="0 0 80 80" width="64" height="64">
            <rect x="4" y="4" width="72" height="72" rx="10" fill="#ffffff"/>
            <rect x="10" y="8" width="8" height="24" fill="#d32f2f"/>
            <rect x="10" y="44" width="8" height="28" fill="#2e7d32"/>
            <line x1="28" y1="12" x2="28" y2="28" stroke="#111" stroke-width="4" stroke-linecap="round"/>
            <line x1="28" y1="48" x2="28" y2="68" stroke="#2e7d32" stroke-width="4" stroke-linecap="round"/>
            <line x1="28" y1="48" x2="46" y2="30" stroke="#2e7d32" stroke-width="4" stroke-linecap="round"/>
            <path d="M58 14 L42 26 M42 26 L44 17 M42 26 L51 27" stroke="#111" stroke-width="3" fill="none" stroke-linecap="round"/>
        </svg>"""
    },
    {
        "num": 3,
        "titre": "Empêcher la réalimentation",
        "justification": "Verrouiller mécaniquement l'appareil de séparation en position ouverte à l'aide d'un cadenas personnel (consignation) et apposer une pancarte d'interdiction de manœuvrer pour éviter toute remise sous tension intempestive.",
        "svg": """<svg viewBox="0 0 80 80" width="64" height="64">
            <rect x="4" y="4" width="72" height="72" rx="10" fill="#ffffff"/>
            <rect x="10" y="8" width="8" height="24" fill="#d32f2f"/>
            <rect x="10" y="44" width="8" height="28" fill="#2e7d32"/>
            <line x1="22" y1="48" x2="22" y2="68" stroke="#2e7d32" stroke-width="3.5"/>
            <line x1="22" y1="48" x2="34" y2="32" stroke="#2e7d32" stroke-width="3.5"/>
            <circle cx="44" cy="48" r="14" fill="#ffffff" stroke="#111" stroke-width="2.5"/>
            <rect x="38" y="47" width="12" height="10" rx="1.5" fill="#111"/>
            <path d="M40 47 V43 A4 4 0 0 1 48 43 V47" fill="none" stroke="#111" stroke-width="2"/>
            <path d="M72 48 L60 48 M60 48 L65 43 M60 48 L65 53" stroke="#111" stroke-width="3" fill="none" stroke-linecap="round"/>
        </svg>"""
    },
    {
        "num": 4,
        "titre": "Contrôler l'absence de tension",
        "justification": "Vérifier l'absence de tension (VAT) au plus près du lieu de travail entre tous les conducteurs actifs et la terre avec un vérificateur normé (EN 61243-3), en testant l'appareil avant et après la mesure.",
        "svg": """<svg viewBox="0 0 80 80" width="64" height="64">
            <rect x="4" y="4" width="72" height="72" rx="10" fill="#ffffff"/>
            <rect x="10" y="8" width="8" height="24" fill="#d32f2f"/>
            <rect x="10" y="44" width="8" height="28" fill="#2e7d32"/>
            <line x1="22" y1="48" x2="22" y2="68" stroke="#2e7d32" stroke-width="3.5"/>
            <line x1="22" y1="48" x2="34" y2="32" stroke="#2e7d32" stroke-width="3.5"/>
            <rect x="38" y="14" width="22" height="32" rx="2" fill="#111"/>
            <rect x="41" y="17" width="16" height="12" fill="#ffffff"/>
            <text x="49" y="26" font-family="Arial" font-size="9" font-weight="bold" text-anchor="middle" fill="#111">0 V</text>
            <path d="M38 38 L28 43 M60 38 L68 44" stroke="#111" stroke-width="2" fill="none"/>
            <path d="M56 64 L44 52 M44 52 L45 60 M44 52 L52 53" stroke="#111" stroke-width="3" fill="none" stroke-linecap="round"/>
        </svg>"""
    },
    {
        "num": 5,
        "titre": "Mettre à la terre, décharger et mettre en court-circuit",
        "justification": "Uniquement APRÈS avoir vérifié l'absence de tension (étape 4), relier les conducteurs à la terre et entre eux pour évacuer les charges capacitives résiduelles et protéger l'intervenant contre tout retour de courant.",
        "svg": """<svg viewBox="0 0 80 80" width="64" height="64">
            <rect x="4" y="4" width="72" height="72" rx="10" fill="#ffffff"/>
            <rect x="10" y="8" width="8" height="24" fill="#d32f2f"/>
            <rect x="10" y="44" width="8" height="28" fill="#2e7d32"/>
            <line x1="24" y1="48" x2="24" y2="68" stroke="#2e7d32" stroke-width="3.5"/>
            <line x1="24" y1="48" x2="36" y2="32" stroke="#2e7d32" stroke-width="3.5"/>
            <path d="M31 40 H48 V54" stroke="#111" stroke-width="3.5" fill="none"/>
            <line x1="38" y1="54" x2="58" y2="54" stroke="#111" stroke-width="3.5"/>
            <line x1="41" y1="60" x2="55" y2="60" stroke="#111" stroke-width="3"/>
            <line x1="45" y1="66" x2="51" y2="66" stroke="#111" stroke-width="2.5"/>
        </svg>"""
    },
    {
        "num": 6,
        "titre": "Baliser et/ou protéger l'installation électrique",
        "justification": "Délimiter matériellement la zone de travail (ruban rouge/blanc, cônes) et poser des écrans ou nappes isolantes sur les parties voisines restées sous tension afin d'éviter tout contact accidentel.",
        "svg": """<svg viewBox="0 0 80 80" width="64" height="64">
            <rect x="4" y="4" width="72" height="72" rx="10" fill="#ffffff"/>
            <rect x="10" y="8" width="8" height="24" fill="#d32f2f"/>
            <rect x="10" y="44" width="8" height="28" fill="#2e7d32"/>
            <line x1="24" y1="48" x2="24" y2="68" stroke="#2e7d32" stroke-width="3.5"/>
            <line x1="24" y1="48" x2="36" y2="32" stroke="#2e7d32" stroke-width="3.5"/>
            <path d="M44 24 L20 38 L38 56" fill="none" stroke="#d32f2f" stroke-width="7" stroke-linejoin="round"/>
            <path d="M44 24 L20 38 L38 56" fill="none" stroke="#ffffff" stroke-width="7" stroke-dasharray="6,6" stroke-linejoin="round"/>
            <path d="M44 24 L20 38 L38 56" fill="none" stroke="#111" stroke-width="1.5" stroke-linejoin="round"/>
            <polygon points="54,32 42,44 48,44 48,58 60,58 60,44 66,44" fill="#d32f2f" stroke="#111" stroke-width="1.5"/>
        </svg>"""
    },
    {
        "num": 7,
        "titre": "Mettre l'installation électrique à disposition",
        "justification": "Une fois l'ensemble des mesures de consignation achevé (étapes 1 à 6), le chargé de consignation délivre l'attestation de consignation et autorise officiellement le début des travaux sur la zone sécurisée.",
        "svg": """<svg viewBox="0 0 80 80" width="64" height="64">
            <rect x="4" y="4" width="72" height="72" rx="10" fill="#ffffff"/>
            <rect x="10" y="8" width="8" height="24" fill="#d32f2f"/>
            <rect x="10" y="44" width="8" height="28" fill="#2e7d32"/>
            <line x1="24" y1="48" x2="24" y2="68" stroke="#2e7d32" stroke-width="3.5"/>
            <line x1="24" y1="48" x2="36" y2="32" stroke="#2e7d32" stroke-width="3.5"/>
            <line x1="34" y1="34" x2="48" y2="70" stroke="#5d4037" stroke-width="3" stroke-linecap="round"/>
            <polygon points="35,35 62,25 68,43 41,53" fill="#ffffff" stroke="#111" stroke-width="1.5"/>
            <polygon points="35,35 44,31.7 46,37.7 37,41" fill="#d32f2f"/>
            <polygon points="53,28.3 62,25 64,31 55,34.3" fill="#d32f2f"/>
            <polygon points="46,37.7 55,34.3 57,40.3 48,43.7" fill="#d32f2f"/>
            <polygon points="39,47 48,43.7 50,49.7 41,53" fill="#d32f2f"/>
        </svg>"""
    },
    {
        "num": 8,
        "titre": "Mettre sous tension",
        "justification": "En toute fin d'intervention, après retrait de l'outillage, des personnes, des mises à la terre et du balisage (ordre inverse), déconsigner l'installation et refermer l'organe de coupure pour remettre sous tension (dossier IN).",
        "svg": """<svg viewBox="0 0 80 80" width="64" height="64">
            <rect x="4" y="4" width="72" height="72" rx="10" fill="#ffffff"/>
            <rect x="10" y="8" width="8" height="36" fill="#d32f2f"/>
            <rect x="10" y="44" width="8" height="28" fill="#2e7d32"/>
            <rect x="30" y="14" width="32" height="44" rx="2" fill="#ffffff" stroke="#111" stroke-width="2.5"/>
            <text x="46" y="33" font-family="Arial" font-size="12" font-weight="bold" text-anchor="middle" fill="#111">I</text>
            <text x="46" y="48" font-family="Arial" font-size="12" font-weight="bold" text-anchor="middle" fill="#111">N</text>
            <path d="M22 48 L30 42 L30 56 L22 62 Z" fill="#f5c6a5" stroke="#111" stroke-width="1.5"/>
        </svg>"""
    }
]

# ==============================================================================
# UTILITAIRES : IDENTITÉ & EXPORTS PDF
# ==============================================================================
def extraire_identite_email(email):
    if not email or "@" not in email:
        return "Non renseigné", ""
    identifiant = email.strip().split("@")[0]
    if "." in identifiant:
        morceaux = identifiant.split(".")
        prenom = "-".join(p.capitalize() for p in morceaux[0].split("-"))
        nom = " ".join(morceaux[1:]).upper()
        return prenom, nom
    return identifiant.capitalize(), ""


def nettoyer_pdf(texte):
    if texte is None:
        return ""
    s = str(texte)
    remplacements = {
        "🟢": "[ACQUIS]",
        "🔴": "[A REVOIR]",
        "⏳": "[EN ATTENTE]",
        "⚠️": "[!]",
        "🎉": "[BRAVO]",
        "→": "->",
        "—": "-",
        "–": "-",
        "’": "'",
        "œ": "oe",
        "Œ": "OE"
    }
    for k, v in remplacements.items():
        s = s.replace(k, v)
    return s.encode("latin-1", errors="replace").decode("latin-1")


def generer_pdf_lmra(item):
    """Génère une fiche PDF A4 de l'exercice LMRA VOLTA pour le classeur élève."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=12)

    prenom, nom = extraire_identite_email(item.get("Email_Eleve", ""))
    nom_complet = f"{prenom} {nom}".strip()

    pdf.set_fill_color(27, 54, 93)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, nettoyer_pdf("FICHE D'ENTRAINEMENT SECURITE - LMRA (MODELE VOLTA)"), ln=True, align="C", fill=True)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(0, 6.5, nettoyer_pdf("Option EMI - College Notre-Dame Dinant - Mr PIRET"), ln=True, align="C", fill=True)
    pdf.ln(5)

    pdf.set_text_color(27, 54, 93)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.cell(0, 6, nettoyer_pdf(f"1. IDENTIFICATION DE L'EXERCICE ({item.get('ID_LMRA', '')})"), ln=True)
    pdf.set_draw_color(27, 54, 93)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)

    pdf.set_text_color(30, 30, 30)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(42, 6, nettoyer_pdf("Eleve :"))
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(0, 6, nettoyer_pdf(f"{nom_complet} ({item.get('Classe', '')}) - {item.get('Email_Eleve', '')}"), ln=True)

    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(42, 6, nettoyer_pdf("Poste / Tache :"))
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(0, 6, nettoyer_pdf(item.get("Poste_Exercice", "")), ln=True)

    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(42, 6, nettoyer_pdf("Date et heure :"))
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(0, 6, nettoyer_pdf(item.get("Date_Heure", "")), ln=True)

    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(42, 6, nettoyer_pdf("Evaluation Prof :"))
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(0, 6, nettoyer_pdf(item.get("Statut", "")), ln=True)
    pdf.ln(4)

    pdf.set_text_color(27, 54, 93)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.cell(0, 6, nettoyer_pdf("2. SYNTHESE DES REPONSES ET JUSTIFICATIONS (A, B, C)"), ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)

    pdf.set_text_color(30, 30, 30)
    pdf.set_font("Helvetica", "", 9.5)
    for bloc in str(item.get("Resume_LMRA", "")).split(" | "):
        pdf.multi_cell(0, 5.5, nettoyer_pdf(f"- {bloc}"), border=1)
        pdf.ln(1.5)

    pdf.ln(3)

    pdf.set_text_color(27, 54, 93)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.cell(0, 6, nettoyer_pdf("3. OBSERVATIONS DE MR PIRET (PIEGES / SECURITE)"), ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)

    pdf.set_text_color(30, 30, 30)
    pdf.set_font("Helvetica", "", 9.5)
    comm = item.get("Commentaire_Prof", "") or "Aucune observation particuliere."
    pdf.multi_cell(0, 6, nettoyer_pdf(comm), border=1)
    pdf.ln(8)

    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(90, 20, nettoyer_pdf(f" Signature Eleve ({nom_complet}) :"), border=1, align="L")
    pdf.cell(10, 20, "", border=0)
    pdf.cell(90, 20, nettoyer_pdf(" Visa Professeur (Mr Piret) :"), border=1, align="L")

    return bytes(pdf.output())


def generer_pdf_regles_or(email_eleve, classe, score, ordre_propose):
    """Génère le récapitulatif PDF A4 de l'exercice des 8 Règles d'Or."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=10)

    prenom, nom = extraire_identite_email(email_eleve)
    nom_complet = f"{prenom} {nom}".strip()

    pdf.set_fill_color(27, 54, 93)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 12.5)
    pdf.cell(0, 9.5, nettoyer_pdf("EXERCICE SECURITE ELECTRIQUE - LES 8 REGLES D'OR (VOLTA)"), ln=True, align="C", fill=True)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, nettoyer_pdf("Option EMI - College Notre-Dame Dinant - Mr PIRET"), ln=True, align="C", fill=True)
    pdf.ln(4)

    pdf.set_text_color(30, 30, 30)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(95, 6, nettoyer_pdf(f"Eleve : {nom_complet} ({classe})"))
    pdf.cell(0, 6, nettoyer_pdf(f"Date : {datetime.now().strftime('%d/%m/%Y %H:%M')}  |  Score : {score}/8"), ln=True)
    pdf.ln(3)

    pdf.set_text_color(27, 54, 93)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, nettoyer_pdf("ORDRE CHRONOLOGIQUE OFFICIEL ET JUSTIFICATIONS TECHNIQUES"), ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2.5)

    for idx, regle in enumerate(REGLES_OR_VOLTA):
        prop = ordre_propose[idx] if idx < len(ordre_propose) else ""
        est_ok = (prop == regle["titre"])
        statut_txt = "OK" if est_ok else f"Erreur (Propose : {prop})"

        pdf.set_fill_color(232, 245, 233) if est_ok else pdf.set_fill_color(255, 235, 238)
        pdf.set_text_color(20, 20, 20)
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(0, 6, nettoyer_pdf(f"Etape {regle['num']} : {regle['titre']}  [{statut_txt}]"), border=1, ln=True, fill=True)
        pdf.set_font("Helvetica", "", 8.3)
        pdf.multi_cell(0, 4.5, nettoyer_pdf(f"Justification : {regle['justification']}"), border=1)
        pdf.ln(1.5)

    return bytes(pdf.output())


# ==============================================================================
# CONNEXION GOOGLE SHEETS AVEC CACHE
# ==============================================================================
@st.cache_resource
def get_gspread_client():
    import gspread
    from google.oauth2.service_account import Credentials
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_info(st.secrets["gsheets"], scopes=scopes)
    return gspread.authorize(creds)


def get_training_sheet():
    client = get_gspread_client()
    return client.open_by_key(SPREADSHEET_ID).sheet1


def get_regles_or_sheet():
    import gspread
    client = get_gspread_client()
    spreadsheet = client.open_by_key(SPREADSHEET_ID)
    try:
        ws = spreadsheet.worksheet("Regles_Or")
    except gspread.WorksheetNotFound:
        ws = spreadsheet.add_worksheet(title="Regles_Or", rows=500, cols=8)
        ws.update("A1:H1", [COLONNES_REGLES_OR])
    return ws


@st.cache_data(ttl=20, show_spinner=False)
def charger_exercices_cache():
    ws = get_training_sheet()
    all_rows = ws.get_all_values()
    if not all_rows or all_rows[0] != COLONNES_ENTRAINEMENT:
        ws.update("A1:H1", [COLONNES_ENTRAINEMENT])
    records = []
    for idx, row in enumerate(all_rows[1:], start=2):
        if any(cell.strip() for cell in row):
            padded = row + [""] * (len(COLONNES_ENTRAINEMENT) - len(row))
            rec = dict(zip(COLONNES_ENTRAINEMENT, padded[:len(COLONNES_ENTRAINEMENT)]))
            rec["_row_idx"] = idx
            records.append(rec)
    return records


@st.cache_data(ttl=20, show_spinner=False)
def charger_regles_or_cache():
    ws = get_regles_or_sheet()
    all_rows = ws.get_all_values()
    if not all_rows or all_rows[0] != COLONNES_REGLES_OR:
        ws.update("A1:H1", [COLONNES_REGLES_OR])
    records = []
    for row in all_rows[1:]:
        if any(cell.strip() for cell in row):
            padded = row + [""] * (len(COLONNES_REGLES_OR) - len(row))
            records.append(dict(zip(COLONNES_REGLES_OR, padded[:len(COLONNES_REGLES_OR)])))
    return records


def charger_exercices():
    if "gsheets" in st.secrets:
        try:
            return charger_exercices_cache(), True
        except Exception as e:
            st.sidebar.warning(f"Mode hors-ligne (Quota/Erreur Sheets : {e})")
    if "exercices_lmra" not in st.session_state:
        st.session_state.exercices_lmra = []
    return st.session_state.exercices_lmra, False


def charger_regles_or(connecte_gsheet):
    if connecte_gsheet:
        try:
            return charger_regles_or_cache()
        except Exception:
            pass
    if "tentatives_regles_or" not in st.session_state:
        st.session_state.tentatives_regles_or = []
    return st.session_state.tentatives_regles_or


def enregistrer_exercice(nouvel_ex, connecte_gsheet):
    if connecte_gsheet:
        ws = get_training_sheet()
        all_rows = ws.get_all_values()
        next_row = len(all_rows) + 1
        ligne = [str(nouvel_ex.get(col, "")) for col in COLONNES_ENTRAINEMENT]
        ws.update(f"A{next_row}:H{next_row}", [ligne])
        st.cache_data.clear()
    else:
        st.session_state.exercices_lmra.append(nouvel_ex)


def enregistrer_tentative_regles_or(tentative, connecte_gsheet):
    if connecte_gsheet:
        ws = get_regles_or_sheet()
        all_rows = ws.get_all_values()
        next_row = len(all_rows) + 1
        ligne = [str(tentative.get(col, "")) for col in COLONNES_REGLES_OR]
        ws.update(f"A{next_row}:H{next_row}", [ligne])
        st.cache_data.clear()
    else:
        if "tentatives_regles_or" not in st.session_state:
            st.session_state.tentatives_regles_or = []
        st.session_state.tentatives_regles_or.append(tentative)


def evaluer_exercice_prof(item, statut_eval, commentaire, connecte_gsheet):
    if connecte_gsheet:
        ws = get_training_sheet()
        row_idx = item["_row_idx"]
        ws.update(f"G{row_idx}:H{row_idx}", [[statut_eval, commentaire]])
        st.cache_data.clear()
    else:
        for ex in st.session_state.exercices_lmra:
            if ex["ID_LMRA"] == item["ID_LMRA"]:
                ex["Statut"] = statut_eval
                ex["Commentaire_Prof"] = commentaire


exercices_lmra, mode_gsheet = charger_exercices()

# ==============================================================================
# BARRE LATÉRALE
# ==============================================================================
with st.sidebar:
    st.title("🛡️ TRAINING SÉCURITÉ")
    st.caption("Atelier EMI • Collège Notre-Dame Dinant • Mr PIRET")
    if mode_gsheet:
        st.success("🟢 Connecté à Google Sheets (Dédié)")
    else:
        st.info("🟡 Mode démonstration local")
    st.divider()

    menu = st.radio(
        "Navigation",
        [
            "📝 Réaliser une LMRA (Élève)",
            "⚡ 8 Règles d'Or (Exercice)",
            "📄 Mes résultats & PDF",
            "🔐 Correction Professeur"
        ]
    )

# ==============================================================================
# VUE 1 : FORMULAIRE D'ENTRAÎNEMENT LMRA VOLTA
# ==============================================================================
if menu == "📝 Réaliser une LMRA (Élève)":
    st.header("🛡️ Entraînement : Analyse des Risques de Dernière Minute (LMRA - VOLTA)")
    st.caption("Inspectez votre poste de travail avant toute opération, repérez les pièges éventuels et justifiez chaque anomalie ou risque.")

    with st.container(border=True):
        st.subheader("1. Identification de l'exercice")
        c1, c2, c3 = st.columns([2, 1, 2])
        email_eleve = c1.text_input("E-mail Chromebook (prenom.nom@...)", placeholder="martin.dupont@ecole.be")
        classe = c2.selectbox("Classe", ["6TQ", "5TQ", "4TQ", "3TQ"])
        poste_exercice = c3.selectbox(
            "Poste / Situation de travail",
            [
                "Exercice LMRA",
                "Course de canards (UAA5)",
                "Câblage armoire électrique (UAA1/UAA2)",
                "Installation pneumatique / électropneumatique",
                "Variateur de fréquence / Moteur asynchrone",
                "Maintenance curative / Dépannage",
                "Autre poste atelier EMI"
            ]
        )
        if email_eleve and "@" in email_eleve:
            p, n = extraire_identite_email(email_eleve)
            if n:
                st.caption(f"👤 Élève identifié : **{p} {n}**")

    with st.container(border=True):
        st.subheader("2. Questionnaire LMRA (VOLTA)")
        st.info("Règle : Si vous cochez **NON** dans les groupes **A** ou **B** (condition non remplie / piège repéré), ou **OUI** dans le groupe **C** (risque présent), vous devez obligatoirement le justifier.")

        justif_a = []
        justif_b = []
        justif_c = []

        def item_lmra(label, key, valeur_justif, liste_cible):
            col_q, col_r = st.columns([3.8, 1.2])
            col_q.markdown(label)
            rep = col_r.radio(
                label,
                ["OUI", "NON"],
                index=None,
                horizontal=True,
                label_visibility="collapsed",
                key=key
            )
            if rep is None:
                return False
            if rep == valeur_justif:
                txt = st.text_input(
                    f"⚠️ Justification obligatoire ({rep}) — « {label.replace(' ?', '')} » :",
                    placeholder="Expliquez le piège constaté ou la mesure de sécurité prise...",
                    key=f"j_{key}"
                )
                if not txt.strip():
                    return False
                liste_cible.append(f"{label.replace(' ?', '')} [{rep}] : {txt.strip()}")
            return True

        # --- GROUPE A ---
        st.markdown("#### A. Connaissances / Informations")
        st.caption("Attendu : OUI. Si vous mettez NON, justifiez ci-dessous.")
        questions_a = [
            ("Je connais ma tâche ?", "tr_a1"),
            ("Je sais quels EPI je dois porter ?", "tr_a2"),
            ("Je connais le contenu des instructions de travail / de la TRA / du permis de travail ?", "tr_a3"),
            ("Connaît-on l'endroit où je travaille ?", "tr_a4"),
            ("Je sais où se trouvent les douches d'urgence, les extincteurs, les lieux de rassemblement et le chemin d'évacuation ?", "tr_a5")
        ]
        ok_a = all(item_lmra(q, k, "NON", justif_a) for q, k in questions_a)

        st.markdown("---")
        # --- GROUPE B ---
        st.markdown("#### B. Conditions pour un travail en toute sécurité")
        st.caption("Attendu : OUI. Si vous mettez NON (piège détecté sur le poste), justifiez ci-dessous.")
        questions_b = [
            ("Mon lieu de travail est-il rangé ?", "tr_b1"),
            ("Mes EPI offrent-ils une protection suffisante ?", "tr_b2"),
            ("Les conditions climatiques sont-elles adaptées ?", "tr_b3"),
            ("Je dispose des bons équipements de travail ?", "tr_b4"),
            ("Mon outil est-il en bon état ?", "tr_b5"),
            ("Mon lieu de travail est-il suffisamment éclairé ?", "tr_b6"),
            ("La partie de l'installation est-elle sécurisée ?", "tr_b7"),
            ("Ma zone de travail est-elle délimitée ?", "tr_b8")
        ]
        ok_b = all(item_lmra(q, k, "NON", justif_b) for q, k in questions_b)

        st.markdown("---")
        # --- GROUPE C ---
        st.markdown("#### C. Risques présents pendant les travaux")
        st.caption("Attendu : NON. Si vous mettez OUI (risque présent), justifiez la mesure de prévention.")
        questions_c = [
            ("Existe-t-il un danger de trébuchement ?", "tr_c1"),
            ("Y a-t-il un danger de chute d'objet ?", "tr_c2"),
            ("Y a-t-il un danger de chute en cas de travail en hauteur ?", "tr_c3"),
            ("Y a-t-il un risque d'électrocution ?", "tr_c4"),
            ("Y a-t-il un risque d'explosion ?", "tr_c5"),
            ("Une exposition à des substances dangereuses est-elle possible ?", "tr_c6"),
            ("Est-il possible de se faire mal et/ou de se cogner ?", "tr_c7"),
            ("Y a-t-il un danger pour l'environnement ?", "tr_c8")
        ]
        ok_c = all(item_lmra(q, k, "OUI", justif_c) for q, k in questions_c)

        tout_rempli = ok_a and ok_b and ok_c
        st.markdown("---")

        if st.button("📤 Envoyer ma LMRA à Mr Piret", type="primary", use_container_width=True, disabled=not tout_rempli):
            if not email_eleve or "@" not in email_eleve:
                st.warning("Veuillez entrer votre adresse e-mail scolaire valide en haut de la page.")
            else:
                st.cache_data.clear()
                liste_fraiche, _ = charger_exercices()
                nums = []
                for x in liste_fraiche:
                    parts = str(x.get("ID_LMRA", "")).split("-")
                    if len(parts) == 3 and parts[2].isdigit():
                        nums.append(int(parts[2]))
                prochain = (max(nums) + 1) if nums else 1
                nouvel_id = f"LMRA-2026-{prochain:03d}"

                blocs = [
                    "Groupe A (NON justifié) -> " + " ; ".join(justif_a) if justif_a else "Groupe A : Tous OUI",
                    "Groupe B (NON justifié) -> " + " ; ".join(justif_b) if justif_b else "Groupe B : Tous OUI",
                    "Groupe C (OUI justifié) -> " + " ; ".join(justif_c) if justif_c else "Groupe C : Tous NON"
                ]

                nouvel_ex = {
                    "ID_LMRA": nouvel_id,
                    "Date_Heure": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "Email_Eleve": email_eleve.strip().lower(),
                    "Classe": classe,
                    "Poste_Exercice": poste_exercice,
                    "Resume_LMRA": " | ".join(blocs),
                    "Statut": "⏳ En attente de correction",
                    "Commentaire_Prof": ""
                }
                enregistrer_exercice(nouvel_ex, mode_gsheet)
                st.success(f"✅ Exercice **{nouvel_id}** transmis à Mr Piret ! Consultez l'onglet **📄 Mes résultats & PDF** après sa correction.")

        if not tout_rempli:
            st.caption("ℹ️ Complétez toutes les lignes A, B et C (ainsi que les justifications demandées) pour activer l'envoi.")

# ==============================================================================
# VUE 2 : EXERCICE DES 8 RÈGLES D'OR VOLTA (AVEC CORRECTION IMMÉDIATE)
# ==============================================================================
elif menu == "⚡ 8 Règles d'Or (Exercice)":
    st.header("⚡ Les Huit Règles d'Or (VOLTA) — Remise dans l'ordre chronologique")
    st.caption("Observez les 8 cartes de consignation électrique ci-dessous, puis replacez-les dans l'ordre chronologique exact (de l'étape 1 à l'étape 8).")

    # Style CSS fidèle aux cartes bleues arrondies VOLTA
    st.markdown("""
    <style>
    .volta-card {
        background: linear-gradient(135deg, #0288d1 0%, #039be5 100%);
        border-top: 6px solid #1a237e;
        border-bottom: 6px solid #b3e5fc;
        border-radius: 18px 4px 18px 4px;
        padding: 12px;
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 10px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.12);
        min-height: 92px;
    }
    .volta-title {
        color: #ffffff;
        font-weight: 700;
        font-size: 0.96rem;
        line-height: 1.25;
    }
    </style>
    """, unsafe_allow_html=True)

    # Initialisation d'un mélange aléatoire stable pendant la tentative
    if "cartes_melangees" not in st.session_state:
        copie = list(REGLES_OR_VOLTA)
        random.shuffle(copie)
        st.session_state.cartes_melangees = copie

    with st.container(border=True):
        st.subheader("1. Identification de l'élève")
        col_e1, col_e2, col_e3 = st.columns([2, 1, 1])
        email_ro = col_e1.text_input("E-mail Chromebook (prenom.nom@...)", placeholder="martin.dupont@ecole.be", key="email_ro")
        classe_ro = col_e2.selectbox("Classe", ["6TQ", "5TQ", "4TQ", "3TQ"], key="classe_ro")
        with col_e3:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔀 Remélanger les cartes", use_container_width=True):
                copie = list(REGLES_OR_VOLTA)
                random.shuffle(copie)
                st.session_state.cartes_melangees = copie
                for i in range(1, 9):
                    if f"choix_etape_{i}" in st.session_state:
                        del st.session_state[f"choix_etape_{i}"]
                st.rerun()

    # Affichage visuel des 8 cartes VOLTA mélangées (2 colonnes de 4 cartes)
    st.subheader("2. Cartes VOLTA à ordonner (en désordre)")
    c_left, c_right = st.columns(2)
    for idx, carte in enumerate(st.session_state.cartes_melangees):
        target = c_left if idx % 2 == 0 else c_right
        with target:
            st.markdown(f"""
            <div class="volta-card">
                <div>{carte['svg']}</div>
                <div class="volta-title">{carte['titre']}</div>
            </div>
            """, unsafe_allow_html=True)

    # Grille de classement de l'étape 1 à l'étape 8
    with st.container(border=True):
        st.subheader("3. Classez les 8 règles de la première à la dernière étape")
        options_titres = ["-- Sélectionnez une règle --"] + [c["titre"] for c in st.session_state.cartes_melangees]

        selections_eleve = []
        col_s1, col_s2 = st.columns(2)
        for etape in range(1, 9):
            col_cible = col_s1 if etape <= 4 else col_s2
            with col_cible:
                choix = st.selectbox(
                    f"Étape {etape} :",
                    options_titres,
                    key=f"choix_etape_{etape}"
                )
                selections_eleve.append(choix)

        toutes_choisies = all(s != "-- Sélectionnez une règle --" for s in selections_eleve)
        doublons = len(set(s for s in selections_eleve if s != "-- Sélectionnez une règle --")) < len([s for s in selections_eleve if s != "-- Sélectionnez une règle --"])

        if doublons:
            st.warning("⚠️ Attention : vous avez sélectionné deux fois la même règle. Chaque étape doit correspondre à une règle unique.")

        if st.button("✅ Vérifier mon classement (Correction immédiate)", type="primary", use_container_width=True, disabled=(not toutes_choisies or doublons)):
            if not email_ro or "@" not in email_ro:
                st.warning("Veuillez d'abord renseigner votre adresse e-mail Chromebook en haut de la page.")
            else:
                score = 0
                erreurs_liste = []
                for idx, regle_attendue in enumerate(REGLES_OR_VOLTA):
                    if selections_eleve[idx] == regle_attendue["titre"]:
                        score += 1
                    else:
                        erreurs_liste.append(f"Étape {idx+1} : choisi '{selections_eleve[idx]}' au lieu de '{regle_attendue['titre']}'")

                # Enregistrement dans Google Sheets (onglet Regles_Or)
                st.cache_data.clear()
                hist_ro = charger_regles_or(mode_gsheet)
                nums_ro = []
                for item_r in hist_ro:
                    parts = str(item_r.get("ID_EX", "")).split("-")
                    if len(parts) == 3 and parts[2].isdigit():
                        nums_ro.append(int(parts[2]))
                next_ro = (max(nums_ro) + 1) if nums_ro else 1

                tentative = {
                    "ID_EX": f"RO-2026-{next_ro:03d}",
                    "Date_Heure": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "Email_Eleve": email_ro.strip().lower(),
                    "Classe": classe_ro,
                    "Score": f"{score}/8",
                    "Resultat": "🟢 Réussi (8/8)" if score == 8 else f"🔴 {score}/8",
                    "Ordre_Propose": " -> ".join(selections_eleve),
                    "Erreurs_Detail": " | ".join(erreurs_liste) if erreurs_liste else "Aucune erreur"
                }
                enregistrer_tentative_regles_or(tentative, mode_gsheet)

                st.divider()
                if score == 8:
                    st.balloons()
                    st.success("🎉 **SUPER ! Les 8 Règles d'Or VOLTA sont parfaitement dans l'ordre (8/8) !** Vous maîtrisez la procédure complète de consignation et déconsignation électrique.")
                else:
                    st.error(f"❌ **Score : {score}/8** — Il y a {8 - score} erreur(s) dans votre ordre chronologique. Étudiez attentivement la correction détaillée ci-dessous :")

                # Affichage de la correction complète avec cartes VOLTA et justifications
                st.subheader("📘 Solution officielle VOLTA et justifications détaillées")
                for idx, regle_ok in enumerate(REGLES_OR_VOLTA):
                    propose_eleve = selections_eleve[idx]
                    est_juste = (propose_eleve == regle_ok["titre"])
                    with st.container(border=True):
                        c_vis, c_txt = st.columns([1.8, 4.2])
                        with c_vis:
                            st.markdown(f"""
                            <div class="volta-card" style="margin-bottom:0;">
                                <div>{regle_ok['svg']}</div>
                                <div class="volta-title">{regle_ok['num']}. {regle_ok['titre']}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        with c_txt:
                            if est_juste:
                                st.markdown(f"🟢 **Étape {regle_ok['num']} : CORRECT** — *{regle_ok['titre']}*")
                            else:
                                st.markdown(f"🔴 **Étape {regle_ok['num']} : ERREUR** — Vous avez placé : ~~*{propose_eleve}*~~")
                                st.markdown(f"👉 **Bonne règle attendue :** **{regle_ok['titre']}**")
                            st.info(f"💡 **Justification :** {regle_ok['justification']}")

                pdf_ro = generer_pdf_regles_or(email_ro, classe_ro, score, selections_eleve)
                p_ro, n_ro = extraire_identite_email(email_ro)
                st.download_button(
                    "📄 Télécharger ma fiche corrigée des 8 Règles d'Or (PDF)",
                    data=pdf_ro,
                    file_name=f"8_Regles_Or_{n_ro}_{p_ro}.pdf".replace(" ", "_"),
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )

# ==============================================================================
# VUE 3 : RÉSULTATS ÉLÈVES & TÉLÉCHARGEMENT PDF (LMRA)
# ==============================================================================
elif menu == "📄 Mes résultats & PDF":
    h1, h2 = st.columns([5, 1])
    h1.header("📄 Suivi des entraînements LMRA & Export PDF")
    if h2.button("🔄 Actualiser", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    if not exercices_lmra:
        st.info("Aucun entraînement LMRA enregistré pour le moment.")
    else:
        options = []
        for ex in exercices_lmra:
            p, n = extraire_identite_email(ex.get("Email_Eleve", ""))
            nom_aff = f"{p} {n}".strip() if n else ex.get("Email_Eleve", "")
            options.append(f"{ex.get('ID_LMRA', '')} — {nom_aff} ({ex.get('Classe', '')}) • {ex.get('Poste_Exercice', '')} [{ex.get('Statut', '')}]")

        idx_sel = st.selectbox(
            "Sélectionnez votre fiche LMRA :",
            range(len(options)),
            index=len(options) - 1,
            format_func=lambda i: options[i]
        )
        ex_sel = exercices_lmra[idx_sel]
        p_sel, n_sel = extraire_identite_email(ex_sel.get("Email_Eleve", ""))

        with st.container(border=True):
            col_info, col_pdf = st.columns([3, 1])
            with col_info:
                st.markdown(f"### {ex_sel.get('ID_LMRA', '')} • {p_sel} {n_sel} ({ex_sel.get('Classe', '')})")
                st.write(f"**Poste :** {ex_sel.get('Poste_Exercice', '')}  |  **Date :** {ex_sel.get('Date_Heure', '')}  |  **Statut :** {ex_sel.get('Statut', '')}")
            with col_pdf:
                pdf_data = generer_pdf_lmra(ex_sel)
                fname = f"{ex_sel.get('ID_LMRA', 'LMRA')}_{n_sel}_{p_sel}.pdf".replace(" ", "_")
                st.download_button(
                    "📄 Télécharger PDF",
                    data=pdf_data,
                    file_name=fname,
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )

            st.divider()
            st.markdown("**Détail de l'analyse LMRA :**")
            for b in str(ex_sel.get("Resume_LMRA", "")).split(" | "):
                st.write(f"- {b}")

            if ex_sel.get("Commentaire_Prof"):
                st.info(f"**💬 Retour de Mr Piret :** {ex_sel.get('Commentaire_Prof')}")

# ==============================================================================
# VUE 4 : CORRECTION PROFESSEUR & CORRECTIF OFFICIEL DES 8 RÈGLES D'OR
# ==============================================================================
elif menu == "🔐 Correction Professeur":
    st.header("🔐 Espace Professeur — Correction LMRA & Correctif 8 Règles d'Or")
    pin = st.text_input("Code PIN Professeur", type="password")

    if pin == CODE_PIN_PROF:
        b1, b2, b3 = st.columns([3, 1, 1])
        b1.success("Session professeur déverrouillée.")
        if b2.button("🔄 Actualiser", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        b3.link_button("📊 Google Sheet", SHEET_URL, use_container_width=True)

        # --- CORRECTIF OFFICIEL DES 8 RÈGLES D'OR (PROJETABLE EN CLASSE) ---
        with st.expander("📘 Correctif officiel & Justifications : Les 8 Règles d'Or VOLTA", expanded=False):
            st.markdown("""
            <style>
            .volta-card-prof {
                background: linear-gradient(135deg, #0288d1 0%, #039be5 100%);
                border-top: 5px solid #1a237e;
                border-bottom: 5px solid #b3e5fc;
                border-radius: 14px 4px 14px 4px;
                padding: 10px;
                display: flex;
                align-items: center;
                gap: 10px;
            }
            .volta-title-prof {
                color: #ffffff;
                font-weight: 700;
                font-size: 0.92rem;
            }
            </style>
            """, unsafe_allow_html=True)

            for regle in REGLES_OR_VOLTA:
                cp1, cp2 = st.columns([1.7, 4.3])
                with cp1:
                    st.markdown(f"""
                    <div class="volta-card-prof">
                        <div>{regle['svg']}</div>
                        <div class="volta-title-prof">Étape {regle['num']} : {regle['titre']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with cp2:
                    st.markdown(f"**Étape {regle['num']} — {regle['titre']}**")
                    st.write(regle["justification"])
                st.divider()

            st.subheader("📊 Historique des résultats élèves (8 Règles d'Or)")
            hist_ro_prof = charger_regles_or(mode_gsheet)
            if not hist_ro_prof:
                st.info("Aucune tentative enregistrée pour les 8 Règles d'Or.")
            else:
                st.dataframe(pd.DataFrame(hist_ro_prof), use_container_width=True, hide_index=True)

        st.divider()

        # --- CORRECTION DES LMRA EN ATTENTE ---
        st.subheader("🛡️ Entraînements LMRA en attente de correction")
        en_attente = [ex for ex in exercices_lmra if "attente" in str(ex.get("Statut", ""))]
        if not en_attente:
            st.info("Aucune LMRA d'entraînement en attente de correction.")
        else:
            for idx, ex in enumerate(en_attente):
                p, n = extraire_identite_email(ex.get("Email_Eleve", ""))
                with st.container(border=True):
                    st.markdown(f"### {ex['ID_LMRA']} — {p} {n} (`{ex['Email_Eleve']}` • {ex['Classe']})")
                    st.caption(f"Poste : {ex['Poste_Exercice']} • Soumis le {ex['Date_Heure']}")
                    for b in str(ex.get("Resume_LMRA", "")).split(" | "):
                        st.write(f"- {b}")

                    comm = st.text_input(
                        "Commentaire pédagogique (pièges trouvés ou manqués) :",
                        placeholder="Ex: Très bien, lampe éteinte et câble au sol repérés ! / Attention : tu n'as pas vu l'absence de balisage.",
                        key=f"comm_{idx}_{ex['ID_LMRA']}"
                    )
                    col_ok, col_ko = st.columns(2)
                    with col_ok:
                        if st.button("🟢 LMRA Acquise (Pièges repérés)", key=f"ok_{ex['ID_LMRA']}", type="primary", use_container_width=True):
                            evaluer_exercice_prof(ex, "🟢 LMRA Acquise", comm.strip(), mode_gsheet)
                            st.toast(f"{ex['ID_LMRA']} validée !")
                            st.rerun()
                    with col_ko:
                        if st.button("🔴 À revoir (Piège(s) non vu(s))", key=f"ko_{ex['ID_LMRA']}", use_container_width=True):
                            evaluer_exercice_prof(ex, "🔴 À revoir (Piège manqué)", comm.strip(), mode_gsheet)
                            st.toast(f"{ex['ID_LMRA']} marquée à revoir.")
                            st.rerun()
    elif pin:
        st.error("Code PIN incorrect.")
