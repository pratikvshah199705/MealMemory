import os
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

import database
import llm as llm_module

database.init()

st.set_page_config(page_title="MealMemory", page_icon="🍳", layout="wide")
st.title("🍳 MealMemory")
st.caption("Tell me what's in your fridge. I'll tell you what to cook.")

# ── Sidebar: history ──────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Recent Recipes")
    history = database.get_recent(10)
    if history:
        for r in history:
            st.markdown("- **{}** — {} min".format(r["name"], r["time_min"] or "?"))
    else:
        st.caption("No recipes saved yet.")
    if st.button("Clear session"):
        for key in ["chain", "messages"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()

# ── Session state ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

# ── Ingredient input ──────────────────────────────────────────────────────────
if not st.session_state.messages:
    with st.form("ingredients_form"):
        ingredients = st.text_area(
            "What ingredients do you have?",
            placeholder="eggs, pasta, garlic, spinach, parmesan, olive oil...",
            height=100,
        )
        submitted = st.form_submit_button("Find recipes →")

    if submitted and ingredients.strip():
        pref = database.build_preference_summary()
        st.session_state.chain = llm_module.build_chain(preference_context=pref)
        prompt = "I have these ingredients: {}. What can I cook?".format(ingredients.strip())
        with st.spinner("Thinking..."):
            response = llm_module.ask(st.session_state.chain, prompt)
        st.session_state.messages = [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": response},
        ]
        st.rerun()

# ── Conversation ──────────────────────────────────────────────────────────────
if st.session_state.messages:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Save recipe shortcut
    with st.expander("💾 Save a recipe to history"):
        col1, col2, col3 = st.columns(3)
        with col1:
            recipe_name = st.text_input("Recipe name")
        with col2:
            cuisine = st.text_input("Cuisine type")
        with col3:
            time_min = st.number_input("Cook time (min)", min_value=1, value=30)
        if st.button("Save"):
            if recipe_name:
                database.save_recipe(recipe_name, cuisine, int(time_min))
                st.success("Saved!")
                st.rerun()

    # Follow-up input
    follow_up = st.chat_input("Ask a follow-up (e.g. 'make it vegetarian', 'something faster')")
    if follow_up:
        st.session_state.messages.append({"role": "user", "content": follow_up})
        with st.spinner("Thinking..."):
            response = llm_module.ask(st.session_state.chain, follow_up)
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()
