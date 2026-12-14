"""
Webhook handlers for Twilio voice events
Member 1: Voice Calling Engine
"""

from fastapi import APIRouter, Request, Form, HTTPException, Response
from fastapi.responses import Response as FastAPIResponse
from typing import Optional
import logging
from datetime import datetime

from app.services.voice_service import voice_service
from app.services.conversation_service import conversation_service, ConversationStage
from app.services.integration_service import integration_service
from app.config.settings import settings

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/voice/handle")
async def handle_voice_call(request: Request):
    """
    Main webhook handler for incoming/answered calls
    This is called by Twilio when a call is answered
    
    Query Parameters:
    - call_id: Our internal call identifier
    - category: 'admission' or 'alumni'
    
    Returns TwiML to control the call
    """
    try:
        # Get parameters
        params = dict(request.query_params)
        call_id = params.get("call_id")
        category = params.get("category")
        
        if not call_id or not category:
            logger.error("Missing call_id or category in webhook")
            return FastAPIResponse(
                content="<Response><Say>Error: Invalid request</Say><Hangup/></Response>",
                media_type="application/xml"
            )
        
        logger.info(f"Handling call {call_id} (category: {category})")
        
        # Get or create conversation
        conversation = conversation_service.get_conversation(call_id)
        if not conversation:
            logger.error(f"Conversation not found for call {call_id}")
            return FastAPIResponse(
                content="<Response><Say>Error: Conversation not found</Say><Hangup/></Response>",
                media_type="application/xml"
            )
        
        # Generate greeting TwiML
        twiml = voice_service.generate_twiml_greeting(category, call_id)
        
        return FastAPIResponse(content=twiml, media_type="application/xml")
        
    except Exception as e:
        logger.error(f"Error handling voice call: {str(e)}", exc_info=True)
        return FastAPIResponse(
            content="<Response><Say>An error occurred</Say><Hangup/></Response>",
            media_type="application/xml"
        )


@router.post("/voice/process")
async def process_voice_response(request: Request):
    """
    Process user's voice response
    This is called after recording user's answer
    
    Query Parameters:
    - call_id: Our internal call identifier
    - stage: Current conversation stage
    
    Form Parameters (from Twilio):
    - RecordingUrl: URL to the recorded audio
    - RecordingSid: Twilio recording SID
    - RecordingDuration: Duration in seconds
    """
    try:
        # Get parameters
        params = dict(request.query_params)
        call_id = params.get("call_id")
        stage = params.get("stage")
        
        # Get form data from Twilio
        form_data = await request.form()
        recording_url = form_data.get("RecordingUrl")
        recording_sid = form_data.get("RecordingSid")
        recording_duration = form_data.get("RecordingDuration")
        digits = form_data.get("Digits")  # For consent/DTMF
        
        logger.info(f"Processing response for call {call_id}, stage {stage}")
        
        conversation = conversation_service.get_conversation(call_id)
        if not conversation:
            logger.error(f"Conversation not found: {call_id}")
            return FastAPIResponse(
                content=voice_service.generate_twiml_completion(conversation.category),
                media_type="application/xml"
            )
        
        # Handle consent stage (DTMF input)
        if stage == "consent":
            if digits == "1":
                # User consented, start asking questions
                first_question = conversation_service.get_first_question(conversation.category)
                
                if first_question:
                    conversation.update_stage(first_question["stage"])
                    twiml = voice_service.generate_twiml_question(
                        question_text=first_question["question"],
                        call_id=call_id,
                        stage=first_question["stage"]
                    )
                    return FastAPIResponse(content=twiml, media_type="application/xml")
            else:
                # User did not consent
                twiml = voice_service.generate_twiml_completion(conversation.category)
                return FastAPIResponse(content=twiml, media_type="application/xml")
        
        # Process voice response
        if not recording_url:
            logger.warning(f"No recording URL provided for call {call_id}")
            # Ask user to repeat
            twiml = voice_service.generate_twiml_question(
                question_text="I'm sorry, I didn't hear that. Could you please repeat?",
                call_id=call_id,
                stage=stage
            )
            return FastAPIResponse(content=twiml, media_type="application/xml")
        
        # Call Member 2's Speech Recognition API
        try:
            # Try actual API first, fall back to mock if unavailable
            try:
                speech_result = await integration_service.recognize_speech(
                    audio_url=recording_url,
                    call_id=call_id,
                    context=conversation.category
                )
            except Exception as api_error:
                logger.warning(f"Speech API failed, using mock: {str(api_error)}")
                speech_result = await integration_service.recognize_speech_mock(
                    audio_url=recording_url,
                    call_id=call_id,
                    context=conversation.category
                )
            
            response_text = speech_result.get("text", "")
            entities = speech_result.get("entities", {})
            is_question = speech_result.get("is_question", False)
            
            logger.info(f"Recognized text: {response_text}")
            
            # Process the response through conversation service
            next_action = conversation_service.process_response(
                call_id=call_id,
                response_text=response_text,
                entities=entities,
                is_question=is_question
            )
            
            logger.info(f"Next action: {next_action.get('action')}")
            
            # Handle next action
            if next_action["action"] == "ask_question":
                # Continue with next question
                conversation.add_exchange("system", next_action["question"])
                twiml = voice_service.generate_twiml_question(
                    question_text=next_action["question"],
                    call_id=call_id,
                    stage=next_action["stage"]
                )
                return FastAPIResponse(content=twiml, media_type="application/xml")
            
            elif next_action["action"] == "answer_question":
                # User asked a question, get answer from Member 3
                try:
                    # Try actual API first
                    try:
                        qa_result = await integration_service.answer_question(
                            question=next_action["question"],
                            category=conversation.category,
                            context=conversation.collected_data
                        )
                    except Exception as qa_error:
                        logger.warning(f"QA API failed, using mock: {str(qa_error)}")
                        qa_result = await integration_service.answer_question_mock(
                            question=next_action["question"],
                            category=conversation.category
                        )
                    
                    answer = qa_result.get("answer", "I'm sorry, I don't have that information right now.")
                    
                    # Speak the answer, then continue with current question
                    conversation.add_exchange("system", answer)
                    
                    # Get current question
                    questions = (
                        conversation_service.admission_questions 
                        if conversation.category == "admission" 
                        else conversation_service.alumni_questions
                    )
                    current_q = None
                    for q in questions:
                        if q["stage"] == conversation.current_stage:
                            current_q = q
                            break
                    
                    # Create TwiML that speaks answer and repeats question
                    from twilio.twiml.voice_response import VoiceResponse
                    response_obj = VoiceResponse()
                    response_obj.say(
                        answer,
                        voice=settings.TTS_VOICE,
                        language=settings.TTS_LANGUAGE
                    )
                    
                    if current_q:
                        response_obj.say(
                            f"Now, {current_q['question']}",
                            voice=settings.TTS_VOICE,
                            language=settings.TTS_LANGUAGE
                        )
                        response_obj.record(
                            action=f"{settings.TWILIO_WEBHOOK_BASE_URL}/api/v1/webhooks/voice/process?call_id={call_id}&stage={current_q['stage']}",
                            method='POST',
                            max_length=30,
                            play_beep=False,
                            timeout=10
                        )
                    
                    return FastAPIResponse(content=str(response_obj), media_type="application/xml")
                    
                except Exception as qa_error:
                    logger.error(f"Failed to answer question: {str(qa_error)}")
                    # Fallback: acknowledge and continue
                    twiml = voice_service.generate_twiml_speak(
                        "I'll make sure our team gets back to you on that. Let's continue."
                    )
                    return FastAPIResponse(content=twiml, media_type="application/xml")
            
            elif next_action["action"] == "clarify":
                # Ask for clarification
                conversation.add_exchange("system", next_action["question"])
                twiml = voice_service.generate_twiml_question(
                    question_text=next_action["question"],
                    call_id=call_id,
                    stage=next_action["stage"]
                )
                return FastAPIResponse(content=twiml, media_type="application/xml")
            
            elif next_action["action"] == "complete":
                # Conversation complete
                logger.info(f"Conversation complete for call {call_id}")
                
                # Store data (in background)
                try:
                    await integration_service.store_call_data(
                        call_id=call_id,
                        phone_number=conversation.phone_number,
                        category=conversation.category,
                        status="completed",
                        transcript=conversation.get_transcript(),
                        collected_data=conversation.collected_data,
                        started_at=conversation.started_at.isoformat(),
                        ended_at=datetime.utcnow().isoformat(),
                        duration=int((datetime.utcnow() - conversation.started_at).total_seconds()),
                        recording_url=recording_url if recording_url else None
                    )
                except Exception as store_error:
                    logger.error(f"Failed to store call data: {str(store_error)}")
                
                # Remove conversation
                conversation_service.remove_conversation(call_id)
                
                # End call
                twiml = voice_service.generate_twiml_completion(conversation.category)
                return FastAPIResponse(content=twiml, media_type="application/xml")
            
            else:
                # Unknown action
                logger.error(f"Unknown action: {next_action.get('action')}")
                twiml = voice_service.generate_twiml_completion(conversation.category)
                return FastAPIResponse(content=twiml, media_type="application/xml")
                
        except Exception as process_error:
            logger.error(f"Error processing response: {str(process_error)}", exc_info=True)
            # Apologize and end call
            from twilio.twiml.voice_response import VoiceResponse
            response_obj = VoiceResponse()
            response_obj.say(
                "I'm sorry, we're experiencing technical difficulties. Please try again later.",
                voice=settings.TTS_VOICE
            )
            response_obj.hangup()
            return FastAPIResponse(content=str(response_obj), media_type="application/xml")
            
    except Exception as e:
        logger.error(f"Critical error in process_voice_response: {str(e)}", exc_info=True)
        return FastAPIResponse(
            content="<Response><Say>An error occurred</Say><Hangup/></Response>",
            media_type="application/xml"
        )


@router.post("/voice/status")
async def handle_status_callback(request: Request):
    """
    Handle status updates from Twilio
    Called for call status changes: initiated, ringing, answered, completed
    
    Form Parameters:
    - CallSid: Twilio call SID
    - CallStatus: initiated, ringing, in-progress, completed, busy, failed, no-answer
    - From: Caller's number
    - To: Recipient's number
    """
    try:
        form_data = await request.form()
        call_sid = form_data.get("CallSid")
        call_status = form_data.get("CallStatus")
        from_number = form_data.get("From")
        to_number = form_data.get("To")
        duration = form_data.get("CallDuration")
        
        logger.info(f"Status callback: {call_sid} - {call_status}")
        
        # You can update call status in database here via Member 4's API
        # For now, just log it
        
        return {"status": "received"}
        
    except Exception as e:
        logger.error(f"Error handling status callback: {str(e)}")
        return {"status": "error", "message": str(e)}
