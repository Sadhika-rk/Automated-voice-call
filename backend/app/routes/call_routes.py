"""
Call management API routes
Member 1: Voice Calling Engine
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
import uuid
import logging

from app.services.voice_service import voice_service
from app.services.conversation_service import conversation_service
from app.services.integration_service import integration_service

logger = logging.getLogger(__name__)

router = APIRouter()


class InitiateCallRequest(BaseModel):
    """Request model for initiating a call"""
    phone_number: str = Field(..., description="Recipient phone number in E.164 format")
    category: str = Field(..., description="Call category: 'admission' or 'alumni'")
    scheduled_at: Optional[str] = Field(None, description="ISO format datetime for scheduling")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")


class CallResponse(BaseModel):
    """Response model for call operations"""
    success: bool
    data: Optional[Dict] = None
    message: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


@router.post("/calls/initiate", response_model=CallResponse)
async def initiate_call(
    request: InitiateCallRequest,
    background_tasks: BackgroundTasks
):
    """
    Initiate an automated outbound call
    
    - **phone_number**: E.164 format phone number (e.g., +919876543210)
    - **category**: Either 'admission' or 'alumni'
    - **scheduled_at**: Optional ISO datetime for future scheduling
    - **metadata**: Additional information about the call
    
    Returns call_id and initial status
    """
    try:
        # Validate category
        if request.category not in ["admission", "alumni"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid category. Must be 'admission' or 'alumni'"
            )
        
        # Generate unique call ID
        call_id = f"call_{uuid.uuid4().hex[:12]}"
        
        logger.info(f"Initiating {request.category} call to {request.phone_number}")
        
        # Create conversation state
        conversation = conversation_service.create_conversation(
            call_id=call_id,
            category=request.category,
            phone_number=request.phone_number
        )
        
        # Initiate call via Twilio
        result = await voice_service.initiate_call(
            phone_number=request.phone_number,
            category=request.category,
            call_id=call_id,
            metadata=request.metadata
        )
        
        return CallResponse(
            success=True,
            data=result,
            message="Call initiated successfully"
        )
        
    except Exception as e:
        logger.error(f"Failed to initiate call: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to initiate call: {str(e)}"
        )


@router.get("/calls/{call_id}", response_model=CallResponse)
async def get_call_status(call_id: str):
    """
    Get current status of a call
    
    Returns:
    - Call status
    - Conversation stage
    - Collected data (if any)
    - Transcript
    """
    try:
        conversation = conversation_service.get_conversation(call_id)
        
        if not conversation:
            raise HTTPException(
                status_code=404,
                detail=f"Call not found: {call_id}"
            )
        
        summary = conversation_service.get_conversation_summary(call_id)
        
        return CallResponse(
            success=True,
            data=summary,
            message="Call status retrieved successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get call status: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve call status: {str(e)}"
        )


@router.get("/calls/{call_id}/transcript", response_model=CallResponse)
async def get_call_transcript(call_id: str):
    """
    Get conversation transcript for a call
    
    Returns the full text transcript of the conversation
    """
    try:
        conversation = conversation_service.get_conversation(call_id)
        
        if not conversation:
            raise HTTPException(
                status_code=404,
                detail=f"Call not found: {call_id}"
            )
        
        transcript = conversation.get_transcript()
        
        return CallResponse(
            success=True,
            data={
                "call_id": call_id,
                "transcript": transcript,
                "conversation_history": conversation.conversation_history
            },
            message="Transcript retrieved successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get transcript: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve transcript: {str(e)}"
        )


@router.get("/calls/active", response_model=CallResponse)
async def get_active_calls():
    """
    Get list of all active calls
    
    Returns all currently ongoing conversations
    """
    try:
        active_calls = []
        
        for call_id, conversation in conversation_service.active_conversations.items():
            active_calls.append({
                "call_id": call_id,
                "category": conversation.category,
                "phone_number": conversation.phone_number,
                "current_stage": conversation.current_stage,
                "started_at": conversation.started_at.isoformat(),
                "duration": (datetime.utcnow() - conversation.started_at).total_seconds()
            })
        
        return CallResponse(
            success=True,
            data={
                "total": len(active_calls),
                "calls": active_calls
            },
            message=f"Found {len(active_calls)} active calls"
        )
        
    except Exception as e:
        logger.error(f"Failed to get active calls: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve active calls: {str(e)}"
        )


@router.post("/calls/{call_id}/complete", response_model=CallResponse)
async def complete_call(call_id: str, background_tasks: BackgroundTasks):
    """
    Mark a call as complete and store data
    
    This endpoint is called internally when a conversation finishes
    """
    try:
        conversation = conversation_service.get_conversation(call_id)
        
        if not conversation:
            raise HTTPException(
                status_code=404,
                detail=f"Call not found: {call_id}"
            )
        
        # Get conversation summary
        summary = conversation_service.get_conversation_summary(call_id)
        
        # Store data via Member 4's API (in background)
        background_tasks.add_task(
            store_call_data_background,
            call_id=call_id,
            phone_number=conversation.phone_number,
            category=conversation.category,
            transcript=conversation.get_transcript(),
            collected_data=conversation.collected_data,
            started_at=conversation.started_at.isoformat(),
            ended_at=datetime.utcnow().isoformat(),
            duration=summary["duration"]
        )
        
        # Remove from active conversations
        conversation_service.remove_conversation(call_id)
        
        return CallResponse(
            success=True,
            data=summary,
            message="Call completed successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to complete call: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to complete call: {str(e)}"
        )


async def store_call_data_background(**kwargs):
    """
    Background task to store call data via Member 4's API
    """
    try:
        await integration_service.store_call_data(**kwargs)
        logger.info(f"Call data stored successfully for {kwargs.get('call_id')}")
    except Exception as e:
        logger.error(f"Failed to store call data in background: {str(e)}")
        # Could implement retry logic or dead letter queue here


@router.delete("/calls/{call_id}", response_model=CallResponse)
async def cancel_call(call_id: str):
    """
    Cancel an ongoing call
    
    Ends the call immediately and cleans up resources
    """
    try:
        conversation = conversation_service.get_conversation(call_id)
        
        if not conversation:
            raise HTTPException(
                status_code=404,
                detail=f"Call not found: {call_id}"
            )
        
        # TODO: End call via Twilio if we have the SID
        # For now, just remove from active conversations
        conversation_service.remove_conversation(call_id)
        
        return CallResponse(
            success=True,
            message=f"Call {call_id} cancelled successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to cancel call: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to cancel call: {str(e)}"
        )
