import streamlit as st
import pandas as pd
from datetime import datetime
from fpdf import FPDF

# ==============================================================================
# CONFIGURATION DE LA PAGE
# ==============================================================================
st.set_page_config(
    page_title="Entraînement LMRA VOLTA - Atelier EMI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

CODE_PIN_PROF = "1234"  # <-- Modifiez votre code secret professeur ici
SPREADSHEET_ID = "17rnEFtNb-pNBKNJL7ffLsh8Yk-OQrYwXEEQ-L_bNt74"  # <-- ID du Sheet dédié
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit"

COLONNES_ENTRAINEMENT = [
    "ID_LMRA", "Date_Heure", "Email_Eleve", "Classe", "Poste_Exercice",
    "Resume_LMRA", "Statut", "Commentaire_Prof"
]

# ==============================================================================
# UTILITAIRES : IDENTITÉ & EXPORT PDF INDIVIDUEL LMRA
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

    # En-tête
    pdf.set_fill_color(27, 54, 93)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, nettoyer_pdf("FICHE D'ENTRAINEMENT SECURITE - LMRA (MODELE VOLTA)"), ln=True, align="C", fill=True)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(0, 6.5, nettoyer_pdf("Option EMI - College Notre-Dame Dinant - Mr PIRET"), ln=True, align="C", fill=True)
    pdf.ln(5)

    # Identification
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

    # Analyse LMRA détaillée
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

    # Retour professeur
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

    # Signatures
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(90, 20, nettoyer_pdf(f" Signature Eleve ({nom_complet}) :"), border=1, align="L")
    pdf.cell(10, 20, "", border=0)
    pdf.cell(90, 20, nettoyer_pdf(" Visa Professeur (Mr Piret) :"), border=1, align="L")

    return bytes(pdf.output())


# ==============================================================================
# CONNEXION GOOGLE SHEETS AVEC CACHE (FEUILLE 1 DU SHEET DÉDIÉ)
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


def charger_exercices():
    if "gsheets" in st.secrets and "COLLEZ_ICI" not in SPREADSHEET_ID:
        try:
            return charger_exercices_cache(), True
        except Exception as e:
            st.sidebar.warning(f"Mode hors-ligne (Quota/Erreur Sheets : {e})")
    if "exercices_lmra" not in st.session_state:
        st.session_state.exercices_lmra = []
    return st.session_state.exercices_lmra, False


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
    st.title("🛡️ TRAINING LMRA")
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
# VUE 2 : RÉSULTATS ÉLÈVES & TÉLÉCHARGEMENT PDF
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
# VUE 3 : CORRECTION PROFESSEUR (SANS PIN SUR LE PC ÉLÈVE)
# ==============================================================================
elif menu == "🔐 Correction Professeur":
    st.header("🔐 Espace Professeur — Correction des entraînements LMRA")
    pin = st.text_input("Code PIN Professeur", type="password")

    if pin == CODE_PIN_PROF:
        b1, b2, b3 = st.columns([3, 1, 1])
        b1.success("Session professeur déverrouillée.")
        if b2.button("🔄 Actualiser", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        b3.link_button("📊 Google Sheet", SHEET_URL, use_container_width=True)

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
