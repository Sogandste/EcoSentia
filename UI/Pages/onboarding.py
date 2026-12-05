import streamlit as st


def onboarding() -> None:
    st.title("EcoSentia Checkpoint")
    st.write(
        "Check whether research supports a design claim inspired by biology. Find papers, see why "
        "they matched, and record what you verified."
    )
    st.markdown(
        '<div class="es-flow" aria-label="Workflow">'
        '<span>Write the claim</span><b aria-hidden="true">→</b>'
        '<span>Search the literature</span><b aria-hidden="true">→</b>'
        '<span>Review the lenses</span><b aria-hidden="true">→</b>'
        '<span>Save your review</span></div>', unsafe_allow_html=True,
    )
    with st.expander("How to use EcoSentia"):
        st.markdown(
            "**Write the claim.** Start with a trait or a design problem. Describe the organism, how the trait might "
            "work in the design, and the conditions you want to test.\n\n"
            "**Search.** Pick your databases and lenses. Check the suggested query before you run it. "
            "The results show where each paper came from and which terms matched.\n\n"
            "**Review.** Read the methods and results of the papers you open. Write down what the researchers tested, "
            "where the studies disagree, and which decisions need a specialist.\n\n"
            "**Save your review.** The report includes your search, sources, and notes. In class, read one or two papers "
            "and explain your assessment with a passage, a comparison, and a limitation."
        )
        st.info(
            "A keyword match can lead to a paper about a different species, scale, or material. Abstracts can leave "
            "out controls or conflicting results. Read the full study before deciding what it supports."
        )
