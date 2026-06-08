import streamlit as st
import numpy as np

# --------------------------
# YOUR EXISTING DEFINITIONS
# --------------------------

PARAMETER_ORDER = [
    "emotion",
    "focus",
    "specificity",
    "intent",
    "formality",
    "directness",
    "examples",
    "length"
]

PARAMETER_ANCHORS = {
    "emotion": {
        "neutral": 0.0,
        "balanced": 0.5,
        "passionate": 1.0
    },
    "focus": {
        "general": 0.0,
        "usability": 0.25,
        "quality": 0.5,
        "price": 0.75,
        "delivery": 1.0
    },
    "specificity": {
        "broad": 0.0,
        "detailed": 1.0
    },
    "intent": {
        "open": 0.0,
        "problem-oriented": 0.33,
        "improvement-oriented": 0.66,
        "comparison": 1.0
    },
    "formality": {
        "friendly": 0.0,
        "neutral": 0.5,
        "direct": 1.0
    },
    "directness": {
        "soft": 0.0,
        "straight": 0.5,
        "sharp": 1.0
    },
    "examples": {
        "none": 0.0,
        "hint": 0.5,
        "example": 1.0
    },
    "length": {
        "short": 0.0,
        "medium": 0.5,
        "long": 1.0
    }
}

PROMPT_PARTS = {
    "focus": {
        "general": "Please describe your overall experience.",
        "usability": "Tell us how easy or difficult the product was to use.",
        "quality": "Comment on the quality of the product and materials.",
        "price": "Share your opinion about the price and value.",
        "delivery": "Describe your shipping and delivery experience."
    },
    "intent": {
        "open": "What would you like us to know?",
        "problem-oriented": "What problems did you encounter?",
        "improvement-oriented": "What should we improve?",
        "comparison": "How does this product compare to others you have used?"
    },
    "emotion": {
        "neutral": "Please share your honest feedback.",
        "balanced": "We appreciate your clear and constructive thoughts.",
        "passionate": "Be direct and passionate so we can improve quickly."
    },
    "specificity": {
        "broad": "Answer in a few concise sentences.",
        "detailed": "Please be as specific as possible with examples."
    },
    "formality": {
        "friendly": "Thanks so much for helping us improve!",
        "neutral": "Thank you for your feedback.",
        "direct": "Your answer will help us fix the most important issues."
    },
    "directness": {
        "soft": "Feel free to answer gently.",
        "straight": "Please be straightforward in your response.",
        "sharp": "Share the full truth, even if it is critical."
    },
    "examples": {
        "none": "",
        "hint": "If possible, include one concrete detail.",
        "example": "For example, describe a specific feature or issue."
    }
}


def nearest_anchor(value, anchors):
    return min(
        anchors.keys(),
        key=lambda label: abs(value - anchors[label])
    )


def select_parameter_labels(theta):
    labels = {}

    for param, value in theta.items():
        if param in PARAMETER_ANCHORS:
            labels[param] = nearest_anchor(
                value,
                PARAMETER_ANCHORS[param]
            )

    return labels


def continuous_prompt(theta):

    labels = select_parameter_labels(theta)

    focus = labels.get("focus", "general")
    intent = labels.get("intent", "open")
    emotion = labels.get("emotion", "neutral")
    specificity = labels.get("specificity", "broad")
    formality = labels.get("formality", "neutral")
    directness = labels.get("directness", "straight")
    examples = labels.get("examples", "none")

    length_value = theta.get("length", 0.5)

    length = int(
        np.clip(
            round(1 + length_value * 3),
            1,
            4
        )
    )

    sentences = [
        PROMPT_PARTS["focus"][focus],
        PROMPT_PARTS["intent"][intent],
        PROMPT_PARTS["emotion"][emotion],
        PROMPT_PARTS["specificity"][specificity],
        PROMPT_PARTS["formality"][formality],
        PROMPT_PARTS["directness"][directness]
    ]

    if examples != "none":
        sentences.append(
            PROMPT_PARTS["examples"][examples]
        )

    return " ".join(
        [s for s in sentences[:length] if s]
    )


# --------------------------
# STREAMLIT UI
# --------------------------

st.set_page_config(
    page_title="Prompt Generator",
    layout="wide"
)

st.title("Prompt Generator")

st.markdown(
    "Adjust parameters to generate a feedback prompt."
)

col1, col2 = st.columns(2)

theta = {}

with col1:

    theta["emotion"] = st.slider(
        "Emotion",
        0.0,
        1.0,
        0.5,
        0.01
    )

    theta["focus"] = st.slider(
        "Focus",
        0.0,
        1.0,
        0.5,
        0.01
    )

    theta["specificity"] = st.slider(
        "Specificity",
        0.0,
        1.0,
        0.5,
        0.01
    )

    theta["intent"] = st.slider(
        "Intent",
        0.0,
        1.0,
        0.5,
        0.01
    )

with col2:

    theta["formality"] = st.slider(
        "Formality",
        0.0,
        1.0,
        0.5,
        0.01
    )

    theta["directness"] = st.slider(
        "Directness",
        0.0,
        1.0,
        0.5,
        0.01
    )

    theta["examples"] = st.slider(
        "Examples",
        0.0,
        1.0,
        0.5,
        0.01
    )

    theta["length"] = st.slider(
        "Length",
        0.0,
        1.0,
        0.5,
        0.01
    )

labels = select_parameter_labels(theta)

st.divider()

st.subheader("Detected Labels")

st.json(labels)

prompt = continuous_prompt(theta)

st.subheader("Generated Prompt")

st.text_area(
    "Prompt",
    value=prompt,
    height=200
)

if st.button("Random Parameters"):
    st.session_state["randomize"] = True