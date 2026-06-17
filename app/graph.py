import base64
import os
from typing import Optional, TypedDict

from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, StateGraph

from app.schemas import CLASS_NAMES, DRClassification

SYSTEM_PROMPT = (
    "You are an ophthalmology assistant trained to grade diabetic retinopathy (DR) "
    "severity from fundus (retina) photographs using the standard 5-class ICDR scale: "
    "0=No DR, 1=Mild, 2=Moderate, 3=Severe, 4=Proliferative DR. "
    "Examine the image for microaneurysms, hemorrhages, hard/soft exudates, venous "
    "beading, and neovascularization, then return a structured classification. "
    "This is for educational/decision-support purposes only, not a final diagnosis."
)


class GraphState(TypedDict):
    image_b64: str
    mime_type: str
    result: Optional[DRClassification]
    error: Optional[str]


def _get_llm() -> ChatGoogleGenerativeAI:
    model_name = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
    return ChatGoogleGenerativeAI(model=model_name, temperature=0)


def classify_node(state: GraphState) -> GraphState:
    llm = _get_llm().with_structured_output(DRClassification)
    message = HumanMessage(
        content=[
            {"type": "text", "text": SYSTEM_PROMPT},
            {
                "type": "image_url",
                "image_url": f"data:{state['mime_type']};base64,{state['image_b64']}",
            },
        ]
    )
    try:
        result = llm.invoke([message])
        return {**state, "result": result, "error": None}
    except Exception as exc:
        return {**state, "result": None, "error": str(exc)}


def build_graph():
    graph = StateGraph(GraphState)
    graph.add_node("classify", classify_node)
    graph.set_entry_point("classify")
    graph.add_edge("classify", END)
    return graph.compile()


_compiled_graph = build_graph()


def run_classification(image_bytes: bytes, mime_type: str) -> dict:
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")
    final_state = _compiled_graph.invoke(
        {"image_b64": image_b64, "mime_type": mime_type, "result": None, "error": None}
    )

    if final_state["error"]:
        raise RuntimeError(final_state["error"])

    result: DRClassification = final_state["result"]
    return {
        "label": result.label,
        "class_name": CLASS_NAMES[result.label],
        "confidence": result.confidence,
        "findings": result.findings,
        "explanation": result.explanation,
        "referral_recommended": result.label >= 2,
    }
