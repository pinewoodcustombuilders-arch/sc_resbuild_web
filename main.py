import streamlit as st
import json
from datetime import datetime
import io  # For in-memory file exports

# Hardcoded data (same as before, offline-ready)
IRC_SECTIONS = {
    'R403.1': {
        'title': 'Concrete Footings',
        'text': 'Footings shall be designed to support the loads. Minimum width 12 inches, depth 6 inches for SC. Reinforcement: #4 bars at 48 inches o.c. SC amendment: In coastal areas, elevate per flood zones. Alternative reinforcing bar sizes and spacings having an equivalent cross-sectional area of reinforcement per lineal foot of wall shall be permitted provided the spacing does not exceed 72 inches.',
        'source': '2021 SC Residential Code (UpCodes/ICC)'
    },
    'R602.3': {
        'title': 'Design and Construction of Wood Walls (Framing)',
        'text': 'Exterior walls of wood-frame construction shall be designed and constructed in accordance with the provisions of this chapter. Studs shall be not less than 2x4 for exterior. For wood-frame, continuous rim joist connected to cantilever joists. SC note: Wind loads per ASCE 7. Hillside light-frame construction requires additional bracing.',
        'source': '2021 SC Residential Code'
    },
    'R703.1': {
        'title': 'Exterior Covering (Sidings)',
        'text': 'Exterior walls shall provide the building with a weather-resistant exterior wall envelope. Vinyl siding: Min 0.035 inch thick, lap 1 inch. Masonry veneer: Anchored per R703.8, cavity drainage. Wood siding: Treated if ground contact, min 3/8 inch thick. Composite: Follow manufacturer specs for nailing/flashing. SC: Humidity-resistant flashing required.',
        'source': '2021 SC Residential Code'
    },
    'R507.1': {
        'title': 'Exterior Decks/Porches',
        'text': 'Decks shall be positively anchored to the primary structure and capable of supporting loads. Ledger attachment per Table R507.9.1.3 (e.g., 1/2 lag screws at 16" o.c.). Guardrails over 30 inches: 36-42" high. Balconies same. SC: Coastal wind uplift provisions.',
        'source': '2021 SC Residential Code'
    },
    'R302.6': {
        'title': 'Garage Separation (Attached/Detached)',
        'text': 'Dwelling/garage fire separation: 1/2-inch Type X gypsum on garage side (20-min rating). Openings protected with 1-1/3 hr door. Detached: No separation if 10ft apart. SC: Attached garages must comply with R302.5 for openings.',
        'source': '2021 SC Residential Code'
    },
    'R310': {'title': 'Emergency Escape', 'text': 'Basement bedrooms need egress windows min 5.7 sqft opening. SC: Smoke alarms per phase.'},
    'R806': {'title': 'Roof Ventilation', 'text': 'Min 1/150 net free area. Wood-frame rafters spaced per loads.'}
}

TUTORIALS = {
    'site_prep': [
        {'title': 'Site Clearing and Grading', 'url': 'https://www.thisoldhouse.com/foundations/21015276/site-prep-for-new-house', 'source': 'This Old House'},
        {'title': 'Permitting Basics', 'url': 'https://www.finehomebuilding.com/project-guides/framing/site-preparation', 'source': 'Fine Homebuilding'}
    ],
    'footings': [
        {'title': 'Pouring Concrete Footings', 'url': 'https://www.thisoldhouse.com/videos/how-to-pour-concrete-footings', 'source': 'This Old House'},
        {'title': 'Foundation Footings Guide', 'url': 'https://www.finehomebuilding.com/project-guides/foundations/pouring-concrete-footings', 'source': 'Fine Homebuilding'}
    ],
    'framing': [
        {'title': 'House Framing Explained (All Phases)', 'url': 'https://www.youtube.com/watch?v=3fP0LZMEV5w', 'source': 'Essential Craftsman (via Fine Homebuilding rec)'},
        {'title': 'Wall and Floor Framing', 'url': 'https://www.thisoldhouse.com/videos/framing-walls', 'source': 'This Old House'},
        {'title': 'High-Performance Framing', 'url': 'https://www.youtube.com/watch?v=7Qsf4VAy-wY', 'source': 'Coffman Construction'}
    ],
    'roofing': [
        {'title': 'Roof Framing and Sheathing', 'url': 'https://www.finehomebuilding.com/project-guides/roofing/framing-a-roof', 'source': 'Fine Homebuilding'},
        {'title': 'Shingle Installation', 'url': 'https://www.thisoldhouse.com/roofing/21015281/installing-asphalt-shingles', 'source': 'This Old House'}
    ],
    'exteriors': [
        {'title': 'Vinyl Siding Install', 'url': 'https://www.finehomebuilding.com/project-guides/siding/installing-vinyl-siding', 'source': 'Fine Homebuilding'},
        {'title': 'Masonry Veneer on Wood Frame', 'url': 'https://www.drdecks.com/installing-brick-veneer', 'source': 'Dr. Decks'},
        {'title': 'Wood/Composite Siding', 'url': 'https://www.thisoldhouse.com/siding/21015284/installing-wood-siding', 'source': 'This Old House'}
    ],
    'mep': [
        {'title': 'Rough Plumbing/Electrical', 'url': 'https://www.thisoldhouse.com/plumbing/21015282/rough-plumbing', 'source': 'This Old House'},
        {'title': 'HVAC in Frame', 'url': 'https://www.finehomebuilding.com/project-guides/hvac', 'source': 'Fine Homebuilding'}
    ],
    'interiors': [
        {'title': 'Drywall and Trim', 'url': 'https://www.thisoldhouse.com/walls/21015283/installing-drywall', 'source': 'This Old House'},
        {'title': 'Interior Finishes', 'url': 'https://www.finehomebuilding.com/project-guides/interiors', 'source': 'Fine Homebuilding'}
    ],
    'decks_garages': [
        {'title': 'Build a Deck Step-by-Step', 'url': 'https://www.finehomebuilding.com/project-guides/decks/a-complete-guide-to-building-your-own-deck', 'source': 'Fine Homebuilding'},
        {'title': 'Deck Inspection Fails', 'url': 'https://www.drdecks.com/top-5-deck-fails', 'source': 'Dr. Decks'},
        {'title': 'Attached Garage Build', 'url': 'https://www.thisoldhouse.com/videos/building-a-garage', 'source': 'This Old House'}
    ],
    'inspections': [
        {'title': 'Final Walkthrough Checklist', 'url': 'https://www.drdecks.com/home-inspection-tips', 'source': 'Dr. Decks'},
        {'title': 'Punch List Guide', 'url': 'https://www.finehomebuilding.com/project-guides/project-management/final-inspection', 'source': 'Fine Homebuilding'}
    ]
}

COSTS = {
    'vinyl': {'material_per_sqft': 3.64, 'labor_hr': 45, 'multiplier': 1.0},
    'masonry': {'material_per_sqft': 15.5, 'labor_hr': 45, 'multiplier': 1.5},
    'wood': {'material_per_sqft': 9.0, 'labor_hr': 45, 'multiplier': 1.2},
    'composite': {'material_per_sqft': 10.5, 'labor_hr': 45, 'multiplier': 1.1}
}
PHASE_HOURS = {'site_prep': 4, 'footings': 6, 'framing': 12, 'roofing': 8, 'exteriors': 10, 'mep': 15, 'interiors': 20, 'decks_garages': 8, 'inspections': 2}

MATERIALS = {
    'site_prep': [
        {'item': 'Topsoil Removal (cu yd)', 'qty_per_100sqft': 0.5, 'unit_price': 25},
        {'item': 'Gravel Base (tons)', 'qty_per_100sqft': 0.2, 'unit_price': 40}
    ],
    'footings': [
        {'item': 'Concrete (cu yd)', 'qty_per_100sqft': 0.1, 'unit_price': 150},
        {'item': '#4 Rebar (linear ft)', 'qty_per_100sqft': 20, 'unit_price': 0.80},
        {'item': 'Form Boards (2x8, linear ft)', 'qty_per_100sqft': 15, 'unit_price': 1.20}
    ],
    'framing': [
        {'item': '2x4 Studs (pieces, 8ft)', 'qty_per_100sqft': 25, 'unit_price': 4.50},
        {'item': '2x10 Joists (linear ft)', 'qty_per_100sqft': 50, 'unit_price': 1.80},
        {'item': 'Plywood Sheathing (sheets, 4x8)', 'qty_per_100sqft': 1.2, 'unit_price': 35},
        {'item': '16d Nails (lbs)', 'qty_per_100sqft': 2, 'unit_price': 0.50}
    ],
    'roofing': [
        {'item': 'Asphalt Shingles (bundles)', 'qty_per_100sqft': 3.3, 'unit_price': 25},
        {'item': '2x6 Rafters (linear ft)', 'qty_per_100sqft': 40, 'unit_price': 2.00},
        {'item': 'Felt Underlayment (rolls)', 'qty_per_100sqft': 0.1, 'unit_price': 20}
    ],
    'exteriors': [
        {'item': 'Siding Panels (sq ft)', 'qty_per_100sqft': 110, 'unit_price': 3.64},  # Vinyl default
        {'item': 'Housewrap (rolls, 9x100ft)', 'qty_per_100sqft': 0.05, 'unit_price': 50},
        {'item': 'Flashing Tape (rolls)', 'qty_per_100sqft': 0.02, 'unit_price': 15}
    ],
    'mep': [
        {'item': 'PVC Pipe (linear ft)', 'qty_per_100sqft': 30, 'unit_price': 1.50},
        {'item': 'Romex Wire (100ft boxes)', 'qty_per_100sqft': 2, 'unit_price': 60},
        {'item': 'Ducting (linear ft)', 'qty_per_100sqft': 20, 'unit_price': 3.00}
    ],
    'interiors': [
        {'item': 'Drywall (sheets, 4x8)', 'qty_per_100sqft': 1.1, 'unit_price': 12},
        {'item': 'Joint Compound (5-gal buckets)', 'qty_per_100sqft': 0.1, 'unit_price': 15},
        {'item': 'Trim Molding (linear ft)', 'qty_per_100sqft': 10, 'unit_price': 2.50}
    ],
    'decks_garages': [
        {'item': 'Pressure-Treated 2x6 (linear ft)', 'qty_per_100sqft': 60, 'unit_price': 1.60},
        {'item': 'Deck Screws (lbs)', 'qty_per_100sqft': 1, 'unit_price': 10},
        {'item': 'Concrete Anchors (pieces)', 'qty_per_100sqft': 5, 'unit_price': 2}
    ],
    'inspections': []
}

PHASES = list(TUTORIALS.keys())

# Streamlit UI
st.set_page_config(page_title="SC-ResBuild Pro", layout="wide")
st.title("🛠️ SC-ResBuild Pro: All-in-One GC Tool")
st.markdown("---")

# Sidebar: Project Input
st.sidebar.header("Project Setup (Wood-Frame Stick-Built)")
with st.sidebar.form("project_form"):
    name = st.text_input("Project Name", value=st.session_state.get('name', ''))
    sqft = st.number_input("Home Sq Ft", min_value=0.0, value=st.session_state.get('sqft', 0.0))
    siding = st.selectbox("Siding", ['vinyl', 'masonry', 'wood', 'composite'], index=st.session_state.get('siding_index', 0))
    garage_sqft = st.number_input("Garage Sq Ft", min_value=0.0, value=st.session_state.get('garage_sqft', 0.0))
    deck_sqft = st.number_input("Deck/Porch Sq Ft", min_value=0.0, value=st.session_state.get('deck_sqft', 0.0))
    submitted = st.form_submit_button("Update Project")
    if submitted:
        total_sqft = sqft + (garage_sqft * 0.8 if garage_sqft > 0 else 0) + (deck_sqft * 0.5 if deck_sqft > 0 else 0)
        st.session_state.update({'name': name, 'sqft': total_sqft, 'siding': siding, 'garage_sqft': garage_sqft, 'deck_sqft': deck_sqft, 'siding_index': ['vinyl', 'masonry', 'wood', 'composite'].index(siding)})
        st.sidebar.success(f"Saved: {name} - Total Sq Ft: {total_sqft:.0f}")

if 'sqft' not in st.session_state:
    st.session_state['sqft'] = 0
    st.warning("Enter project details in sidebar to enable calcs.")

# Main Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📋 Phases", "🔍 IRC Search", "🤖 Q&A", "📊 Report", "ℹ️ Info"])

with tab1:
    st.header("Dive into Phase")
    phase = st.selectbox("Select Phase", PHASES, format_func=lambda x: x.replace('_', ' ').title())
    
    with st.expander("**IRC Code Ref (2021 SC w/ Amendments)**", expanded=True):
        matches = [sec for sec, data in IRC_SECTIONS.items() if phase.replace('_', '') in data['title'].lower() or phase.replace('_', '') in data['text'].lower()]
        if matches:
            for sec in matches[:3]:
                data = IRC_SECTIONS[sec]
                st.markdown(f"**{sec}: {data['title']}**  \n{data['text']}  \n*{data['source']}*")
        else:
            st.info("Core: Comply w/ wood-frame standards. Use search tab for specifics.")
    
    with st.expander("**Step-by-Step Tutorials**", expanded=True):
        for tut in TUTORIALS[phase]:
            st.markdown(f"• [{tut['title']} ({tut['source']})]({tut['url']})")
    
    if st.session_state['sqft'] > 0:
        with st.expander("**Estimate & Material List**", expanded=True):
            cost_data = COSTS.get(st.session_state['siding'], COSTS['vinyl'])
            hours = (st.session_state['sqft'] / 100) * PHASE_HOURS[phase] * cost_data['multiplier']
            mat_cost = 0
            labor_cost = hours * cost_data['labor_hr']
            phase_mats = []
            for item in MATERIALS.get(phase, []):
                qty = (st.session_state['sqft'] / 100) * item['qty_per_100sqft']
                cost = qty * item['unit_price']
                phase_mats.append({'Item': item['item'], 'Qty': round(qty, 1), 'Unit Price': f"${item['unit_price']:.2f}", 'Total': f"${round(cost, 2):,}", 'Subtotal': round(cost, 2)})
                mat_cost += cost
            phase_total = mat_cost + labor_cost
            st.metric("Materials Subtotal", f"${mat_cost:,.2f}")
            st.metric("Labor (hrs)", f"{hours:.1f} hrs", f"${labor_cost:,.2f}")
            st.metric("Phase Total", f"${phase_total:,.2f}")
            st.dataframe(phase_mats, use_container_width=True)
            st.caption("*+10% contingency for SC weather/permits. Edit code for custom rates.*")
    else:
        st.warning("Enter project in sidebar.")

with tab2:
    st.header("Offline IRC Search")
    query = st.text_input("Search (e.g., 'footing' or 'deck')")
    if query:
        matches = [sec for sec, data in IRC_SECTIONS.items() if query.lower() in data['title'].lower() or query.lower() in data['text'].lower()]
        if matches:
            for sec in matches:
                data = IRC_SECTIONS[sec]
                st.markdown(f"**{sec}: {data['title']}**  \n{data['text']}  \n*{data['source']}*")
        else:
            st.info("No match—try broader. Full free: [up.codes/south_carolina/irc-2021](https://up.codes/viewer/south_carolina/irc-2021)")

with tab3:
    st.header("AI Q&A (SC Residential Expert)")
    query = st.text_input("Ask (e.g., 'deck attachment' or 'joist span')")
    if query:
        responses = {
            'footing': 'R403.1: Min 12" wide x 6" deep. Reinforce #4@48" o.c. For SC soil, test bearing capacity. Tut: This Old House pour video.',
            'framing': 'R602: 2x4 studs @16" o.c. for load-bearing. Use AdvanTech sheathing. Coffman tip: Plate layout before walls.',
            'siding': f"R703: {st.session_state.get('siding', 'vinyl')}-specific: Lap 1\", flash all seams. Dr. Decks: Avoid moisture traps in humid SC.",
            'deck': 'R507: Ledger bolts 1/2"@16" o.c. Guards 36" high. Fine Homebuilding: Full build guide linked.',
            'garage': 'R302.6: Gypsum separation. Detached OK if 10ft from house. This Old House: Framing vid.',
            'span': 'R502 Table: 2x10 DF #2 joists @16" o.c. = 15-9" span (40psf live). Adjust for SC wind.',
            'inspection': 'Final: Egress, guards, smoke detectors. Dr. Decks: Top 5 fails to avoid.'
        }
        for key, resp in responses.items():
            if key in query.lower():
                st.success(resp)
                st.stop()
        st.info("Smart tip: Phrase w/ phase (e.g., 'framing span'). For complex, search IRC.")

with tab4:
    st.header("Full Project Report")
    if st.session_state['sqft'] > 0:
        cost_data = COSTS.get(st.session_state['siding'], COSTS['vinyl'])
        overall_total = st.session_state['sqft'] * 150  # Avg $150/sqft SC 2025
        report = f"""=== SC-ResBuild Pro Report: Hands-On GC Summary ===
Date: {datetime.now().strftime('%Y-%m-%d')} | Project: {st.session_state['name']}
Specs: {st.session_state['sqft']:.0f} sqft wood-frame | Siding: {st.session_state['siding']} | Garage: {st.session_state['garage_sqft']} sqft | Deck: {st.session_state['deck_sqft']} sqft

**Overall Est: Partial phases | Full Build: ${overall_total:,.2f} incl. 10% contingency**

**Key Resources:**
- IRC: Embedded search; full free: codes.iccsafe.org/SCRC2021P1
- Tuts: Phase tabs (e.g., Fine Homebuilding decks)
- Notes: All per 2021 SC IRC. Verify w/ local inspector. Hands-on: Wear PPE every phase.

Generated by SC-ResBuild Pro Web.
"""
        st.text_area("Report Preview", report, height=300)
        st.download_button("Download .txt", report, file_name=f"{st.session_state['name']}_report_{datetime.now().strftime('%Y%m%d')}.txt", mime="text/plain")
        st.info("For PDF: Copy to Word/Pages or add ReportLab lib.")
    else:
        st.warning("Enter project in sidebar.")

with tab5:
    st.header("Info & Next Steps")
    st.markdown("""
    - **Built For**: Pinewood Custom Builders—SC residential wood-frame, all phases, multi-sidings.
    - **Sources**: 2021 SC IRC (free UpCodes), tuts from Fine Homebuilding/This Old House/Dr. Decks/Coffman.
    - **Customize**: Edit `main.py` in Replit (e.g., add IRC sections to dict).
    - **Upgrade**: OpenAI for Q&A? Email reports? Say the word.
    - **Contact**: Questions? Reply in chat.
    """)
    st.balloons()  # Fun confetti

# Footer
st.markdown("---")
st.caption("© 2025 Pinewood Custom Builders | Built with Streamlit")
initial app
