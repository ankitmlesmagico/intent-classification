"""
API Routes
All endpoint definitions for the classification service.
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import os
import time

from app.config import get_intents_list, get_entity_types_list
from app.models import (
    UserInput,
    ClassificationResponse,
    BatchClassificationResponse,
)
from app.core.chain import classification_chain


router = APIRouter()

@router.get("/")
async def get_ui():
    """Serve the HTML tester."""
    # Go up 3 levels from api/routes.py to find index.html
    base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    file_path = os.path.join(base_path, "index.html")
    return FileResponse(file_path)


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "chain_ready": classification_chain.is_ready,
    }


@router.get("/intents")
async def list_intents():
    """List all available intents."""
    return {"intents": get_intents_list()}


@router.get("/entity-types")
async def list_entity_types():
    """List all available entity types."""
    return {"entity_types": get_entity_types_list()}


@router.post("/classify", response_model=ClassificationResponse)
async def classify_message(request: UserInput):
    """
    Classify user intent and extract entities from the message.
    
    Args:
        request: UserInput containing the text to classify
        
    Returns:
        ClassificationResponse with intent and entities
    """
    if not classification_chain.is_ready:
        raise HTTPException(
            status_code=503,
            detail="Classification service not initialized. Check API Key."
        )
    
    try:
        start_time = time.time()
        result = await classification_chain.aclassify(request.text)
        end_time = time.time()
        
        processing_time = end_time - start_time
        
        # Hardcoded logic for "other" intent
        response_message = None
        if result.intent == "other":
            other_type = getattr(result.entities, "other_type", "null")
            
            if other_type == "intro":
                response_message = "I am the NABH Assistant. I can help you with the accreditation form, specific field questions, and document validations."
            elif other_type == "abusive":
                response_message = "Please maintain professional language. I am here to assist with NABH accreditation only."
            elif other_type == "off_topic":
                response_message = "I can only assist with NABH related queries. Please ask something about the accreditation process."
        
        return ClassificationResponse(
            success=True, 
            data=result,
            processing_time=processing_time,
            response_message=response_message
        )
    except Exception as e:
        return ClassificationResponse(success=False, error=str(e))


@router.post("/batch-classify", response_model=BatchClassificationResponse)
async def batch_classify(requests: list[UserInput]):
    """
    Classify multiple messages in batch.
    
    Args:
        requests: List of UserInput objects
        
    Returns:
        BatchClassificationResponse with list of results
    """
    results = []
    for request in requests:
        result = await classify_message(request)
        results.append(result)
    return BatchClassificationResponse(results=results)
