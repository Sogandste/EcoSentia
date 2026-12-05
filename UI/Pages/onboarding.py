import streamlit as st


def onboarding() -> None:
    st.title("EcoSentia Checkpoint")
    st.write(
        "Interrogate a biomimetic design claim before you act on it. Gather literature, trace why it was "
        "retrieved, and record what you can verify about the transfer from biology to design."
    )
    st.markdown(
        '<div class="es-flow" aria-label="Workflow">'
        '<span>Frame the claim</span><b aria-hidden="true">→</b>'
        '<span>Screen the literature</span><b aria-hidden="true">→</b>'
        '<span>Review the lenses</span><b aria-hidden="true">→</b>'
        '<span>Export your reasoning</span></div>', unsafe_allow_html=True,
    )
    with st.expander("First visit · How to use EcoSentia"):
        st.markdown(
            "**Frame.** Start with a biological trait or a design challenge. Both routes converge on the same "
            "translation step: state the organism, proposed mechanism, function and operating conditions. "
            "The output is one claim you can test.\n\n"
            "**Screen.** Choose literature sources and check the suggested search. The output is a traceable "
            "set of titles, abstracts and source statuses. Shared terms help you decide what to open.\n\n"
            "**Review.** Work through the lens questions and inspect the methods and results of relevant papers. "
            "Record what was actually tested, disagreements and decisions that require expertise. The output is "
            "your review and an optional set of questions for further work.\n\n"
            "**Export.** Download the report with the provenance, your notes and open questions. "
            "In class, read one or two sources and justify your decision using a passage, a comparator and a limitation."
        )
        st.info(
            "A paper can share the claim’s vocabulary while examining a different species, scale or material. "
            "Abstracts can omit controls and conflicting results. Search coverage depends on source access, indexing "
            "and the words you enter. EcoSentia uses text matching and templates. You judge the full studies."
        )
