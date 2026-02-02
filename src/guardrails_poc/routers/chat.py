from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str
    phase: int = 1  # 1 = native, 2 = llm-based, 3 = guardrails.ai


class ChatResponse(BaseModel):
    response: str
    status: str
    guardrail_details: dict | None = None


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Process a chat message through the guardrails pipeline.

    - phase=1: Native regex-based guardrails
    - phase=2: LLM-based guardrails
    - phase=3: Guardrails.ai integration
    """
    if request.phase == 1:
        from guardrails_poc.phase1_native.graph import build_phase1_graph
        graph = build_phase1_graph()
    elif request.phase == 2:
        from guardrails_poc.phase2_llm.graph import build_phase2_graph
        graph = build_phase2_graph()
    elif request.phase == 3:
        from guardrails_poc.phase3_guardrails_ai.graph import build_phase3_graph
        graph = build_phase3_graph()
    else:
        return ChatResponse(
            response="Invalid phase. Use 1, 2, or 3.",
            status="error",
            guardrail_details=None,
        )

    result = await graph.ainvoke({
        "user_input": request.message,
        "status": "pending",
        "messages": [],
    })

    return ChatResponse(
        response=result.get("final_response", "No response generated"),
        status=result.get("status", "unknown"),
        guardrail_details={
            "input_guardrail": result.get("input_guardrail_result"),
            "output_guardrail": result.get("output_guardrail_result"),
        },
    )
