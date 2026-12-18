import os, json
from typing import Any

POLICIES = [
    {"id":"POL-OBS-01", "text":"When documentation indicates a change from the resident's baseline, route the record to the designated clinical reviewer for comparison with the current care plan."},
    {"id":"POL-DOC-02", "text":"If a source document is incomplete or ambiguous, request clarification. Do not infer missing clinical facts."},
    {"id":"POL-FALL-03", "text":"Potential safety concerns must be reviewed by qualified facility staff against the resident's current plan and facility policy."},
]

class DemoProvider:
    def analyze(self, text: str) -> list[dict[str, Any]]:
        low = text.lower()
        suggestions = []
        if any(w in low for w in ["fall", "unsteady", "mobility"]):
            suggestions.append({"title":"Review mobility and safety documentation", "summary":"A mobility or safety-related observation appears in the uploaded document.", "rationale":"Compare the documented observation with the current resident baseline and approved care plan.", "source_reference":"Uploaded assessment · extracted text", "review_role":"Nurse / Care Manager", "missing_info":"Confirm current baseline, date of observation, and whether the care plan has already been updated."})
        if any(w in low for w in ["weight", "nutrition", "appetite"]):
            suggestions.append({"title":"Review nutrition-related documentation", "summary":"The document contains a nutrition, appetite, or weight-related reference.", "rationale":"A qualified reviewer should compare the observation with recent measurements and the current care plan.", "source_reference":"Uploaded assessment · extracted text", "review_role":"Nurse / Dietitian", "missing_info":"Confirm dated measurements, trend, and relevant existing care-plan entries."})
        if not suggestions:
            suggestions.append({"title":"Review assessment for care-plan relevance", "summary":"The assessment was processed; no specific workflow category was confidently identified by the demo rules.", "rationale":"A qualified reviewer should inspect the original document and determine whether any follow-up is needed.", "source_reference":"Uploaded assessment · full document", "review_role":"Nurse / Care Manager", "missing_info":"Manual review required; the demo provider does not infer clinical meaning."})
        return suggestions

class OpenAIProvider:
    def analyze(self, text: str) -> list[dict[str, Any]]:
        from openai import OpenAI
        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0,
            response_format={"type":"json_object"},
            messages=[
                {"role":"system","content":"You extract administrative workflow review candidates from fictional healthcare assessment text. Do not diagnose, prescribe, or issue care instructions. Return JSON {suggestions:[{title,summary,rationale,source_reference,review_role,missing_info}]}. Suggestions are drafts for qualified human review. Do not invent facts; identify uncertainty and missing information."},
                {"role":"user","content":text[:18000]},
            ])
        data = json.loads(response.choices[0].message.content or "{}")
        out = data.get("suggestions", [])
        required = {"title","summary","rationale","source_reference","review_role","missing_info"}
        if not isinstance(out, list) or not all(isinstance(x, dict) and required <= x.keys() for x in out):
            raise ValueError("AI response did not match the required suggestion schema")
        return out[:8]

def get_provider():
    if os.getenv("AI_PROVIDER", "demo").lower() == "openai" and os.getenv("OPENAI_API_KEY"):
        return OpenAIProvider()
    return DemoProvider()
