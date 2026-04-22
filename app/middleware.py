from fastapi import Request
from fastapi.responses import JSONResponse
import json


async def sgi_middleware(request: Request, call_next):
    """
    SGI (Synthetically Generated Information) Compliance Middleware.

    Injects mandatory SGI_LABEL and DISCLAIMER into every API response
    as per Indian AI governance requirements.
    """
    response = await call_next(request)

    # Only process JSON responses
    if not response.headers.get("content-type", "").startswith("application/json"):
        return response

    # Collect response body
    body = b""
    async for chunk in response.body_iterator:
        body += chunk

    # Wrap response with compliance headers
    try:
        original_data = body.decode("utf-8")

        # Check if already wrapped
        try:
            parsed = json.loads(original_data)
            if "SGI_LABEL" in parsed:
                # Already compliant, return as-is
                return JSONResponse(content=parsed)
        except json.JSONDecodeError:
            pass

        # Wrap with compliance structure
        wrapped_response = {
            "SGI_LABEL": "Synthetically Generated Information",
            "DISCLAIMER": "This AI-generated response is not legal advice. Consult a licensed lawyer.",
            "data": original_data
        }

        return JSONResponse(content=wrapped_response)

    except Exception as e:
        # On error, still return with disclaimer
        return JSONResponse(
            status_code=500,
            content={
                "SGI_LABEL": "Synthetically Generated Information",
                "DISCLAIMER": "This AI-generated response is not legal advice. Consult a licensed lawyer.",
                "error": str(e)
            }
        )
