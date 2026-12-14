"""
Conversation Service - Manages conversation flow and state
Member 1: Conversation Controller
"""

from typing import Dict, List, Optional, Any
from enum import Enum
import logging
from datetime import datetime
import uuid

from app.config.settings import settings

logger = logging.getLogger(__name__)


class ConversationStage(str, Enum):
    """Conversation stages"""
    CONSENT = "consent"
    GREETING = "greeting"
    COLLECT_NAME = "collect_name"
    COLLECT_RANK = "collect_rank"
    COLLECT_MARKS = "collect_marks"
    COLLECT_COURSE = "collect_course"
    COLLECT_EMPLOYMENT = "collect_employment"
    COLLECT_ORGANIZATION = "collect_organization"
    COLLECT_HIGHER_STUDIES = "collect_higher_studies"
    ANSWERING_QUESTION = "answering_question"
    COMPLETION = "completion"


class ConversationState:
    """
    Maintains state for an ongoing conversation
    """
    
    def __init__(self, call_id: str, category: str, phone_number: str):
        self.call_id = call_id
        self.category = category
        self.phone_number = phone_number
        self.current_stage = ConversationStage.GREETING
        self.collected_data: Dict[str, Any] = {}
        self.conversation_history: List[Dict] = []
        self.started_at = datetime.utcnow()
        self.last_activity = datetime.utcnow()
        self.retry_count = 0
        
    def add_exchange(self, speaker: str, text: str, metadata: Optional[Dict] = None):
        """Add a conversation exchange"""
        self.conversation_history.append({
            "speaker": speaker,
            "text": text,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {}
        })
        self.last_activity = datetime.utcnow()
    
    def update_stage(self, stage: ConversationStage):
        """Update current conversation stage"""
        logger.info(f"Call {self.call_id}: Stage {self.current_stage} -> {stage}")
        self.current_stage = stage
        self.retry_count = 0
    
    def add_data(self, key: str, value: Any):
        """Add collected data"""
        self.collected_data[key] = value
        logger.info(f"Call {self.call_id}: Collected {key} = {value}")
    
    def get_transcript(self) -> str:
        """Get full conversation transcript"""
        return "\n".join([
            f"{exchange['speaker']}: {exchange['text']}"
            for exchange in self.conversation_history
        ])
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "call_id": self.call_id,
            "category": self.category,
            "phone_number": self.phone_number,
            "current_stage": self.current_stage,
            "collected_data": self.collected_data,
            "conversation_history": self.conversation_history,
            "started_at": self.started_at.isoformat(),
            "last_activity": self.last_activity.isoformat()
        }


class ConversationService:
    """
    Service for managing conversation flow
    """
    
    def __init__(self):
        # In-memory storage for active conversations
        # In production, use Redis or database
        self.active_conversations: Dict[str, ConversationState] = {}
        
        # Define question sequences
        self.admission_questions = [
            {
                "stage": ConversationStage.COLLECT_NAME,
                "question": "May I know your name please?",
                "field": "name",
                "expected_entity": "name"
            },
            {
                "stage": ConversationStage.COLLECT_RANK,
                "question": "What is your entrance examination rank?",
                "field": "entrance_rank",
                "expected_entity": "entrance_rank"
            },
            {
                "stage": ConversationStage.COLLECT_MARKS,
                "question": "What percentage did you score in your 12th standard?",
                "field": "marks_12th",
                "expected_entity": "marks"
            },
            {
                "stage": ConversationStage.COLLECT_COURSE,
                "question": "Which course are you interested in?",
                "field": "preferred_course",
                "expected_entity": "course"
            }
        ]
        
        self.alumni_questions = [
            {
                "stage": ConversationStage.COLLECT_NAME,
                "question": "May I confirm your name please?",
                "field": "name",
                "expected_entity": "name"
            },
            {
                "stage": ConversationStage.COLLECT_EMPLOYMENT,
                "question": "Are you currently employed?",
                "field": "employment_status",
                "expected_entity": "employment_status"
            },
            {
                "stage": ConversationStage.COLLECT_ORGANIZATION,
                "question": "Could you please tell me the name of your organization?",
                "field": "organization",
                "expected_entity": "organization"
            },
            {
                "stage": ConversationStage.COLLECT_HIGHER_STUDIES,
                "question": "Are you pursuing any higher studies?",
                "field": "higher_studies",
                "expected_entity": "higher_studies"
            }
        ]
    
    def create_conversation(
        self, 
        call_id: str, 
        category: str, 
        phone_number: str
    ) -> ConversationState:
        """
        Create a new conversation state
        
        Args:
            call_id: Unique call identifier
            category: 'admission' or 'alumni'
            phone_number: Recipient phone number
            
        Returns:
            ConversationState instance
        """
        conversation = ConversationState(call_id, category, phone_number)
        self.active_conversations[call_id] = conversation
        
        logger.info(f"Created conversation for call {call_id} (category: {category})")
        return conversation
    
    def get_conversation(self, call_id: str) -> Optional[ConversationState]:
        """Get conversation by call_id"""
        return self.active_conversations.get(call_id)
    
    def remove_conversation(self, call_id: str):
        """Remove conversation from active list"""
        if call_id in self.active_conversations:
            del self.active_conversations[call_id]
            logger.info(f"Removed conversation {call_id}")
    
    def get_first_question(self, category: str) -> Dict:
        """
        Get the first question for a category
        
        Args:
            category: 'admission' or 'alumni'
            
        Returns:
            Question dict
        """
        questions = self.admission_questions if category == "admission" else self.alumni_questions
        return questions[0] if questions else None
    
    def get_next_question(
        self, 
        call_id: str, 
        current_stage: ConversationStage
    ) -> Optional[Dict]:
        """
        Determine the next question based on current stage
        
        Args:
            call_id: Call identifier
            current_stage: Current conversation stage
            
        Returns:
            Next question dict or None if conversation complete
        """
        conversation = self.get_conversation(call_id)
        if not conversation:
            logger.error(f"Conversation not found: {call_id}")
            return None
        
        questions = (
            self.admission_questions 
            if conversation.category == "admission" 
            else self.alumni_questions
        )
        
        # Find current question index
        current_index = -1
        for i, q in enumerate(questions):
            if q["stage"] == current_stage:
                current_index = i
                break
        
        # Return next question
        if current_index >= 0 and current_index < len(questions) - 1:
            return questions[current_index + 1]
        
        # No more questions
        return None
    
    def process_response(
        self, 
        call_id: str, 
        response_text: str,
        entities: Dict,
        is_question: bool = False
    ) -> Dict:
        """
        Process a user response and determine next action
        
        Args:
            call_id: Call identifier
            response_text: User's spoken response (from Member 2)
            entities: Extracted entities (from Member 2)
            is_question: Whether user asked a question
            
        Returns:
            Dict with next action information
        """
        conversation = self.get_conversation(call_id)
        if not conversation:
            return {
                "action": "error",
                "message": "Conversation not found"
            }
        
        # Add to history
        conversation.add_exchange("user", response_text, {"entities": entities})
        
        # If user asked a question, handle separately
        if is_question:
            return {
                "action": "answer_question",
                "question": response_text,
                "current_stage": conversation.current_stage
            }
        
        # Extract expected data based on current stage
        questions = (
            self.admission_questions 
            if conversation.category == "admission" 
            else self.alumni_questions
        )
        
        current_question = None
        for q in questions:
            if q["stage"] == conversation.current_stage:
                current_question = q
                break
        
        if not current_question:
            logger.warning(f"No question found for stage {conversation.current_stage}")
            return {
                "action": "error",
                "message": "Invalid conversation stage"
            }
        
        # Check if we got the expected entity
        expected_field = current_question["field"]
        expected_entity = current_question["expected_entity"]
        
        if expected_entity in entities and entities[expected_entity]:
            # Successfully collected data
            conversation.add_data(expected_field, entities[expected_entity])
            
            # Get next question
            next_question = self.get_next_question(call_id, conversation.current_stage)
            
            if next_question:
                # Move to next stage
                conversation.update_stage(next_question["stage"])
                return {
                    "action": "ask_question",
                    "question": next_question["question"],
                    "stage": next_question["stage"]
                }
            else:
                # Conversation complete
                conversation.update_stage(ConversationStage.COMPLETION)
                return {
                    "action": "complete",
                    "collected_data": conversation.collected_data
                }
        else:
            # Didn't get expected entity - ask for clarification
            conversation.retry_count += 1
            
            if conversation.retry_count >= settings.MAX_RETRY_ATTEMPTS:
                # Too many retries, skip this question
                logger.warning(f"Max retries reached for {expected_field}, skipping")
                next_question = self.get_next_question(call_id, conversation.current_stage)
                
                if next_question:
                    conversation.update_stage(next_question["stage"])
                    return {
                        "action": "ask_question",
                        "question": next_question["question"],
                        "stage": next_question["stage"]
                    }
                else:
                    conversation.update_stage(ConversationStage.COMPLETION)
                    return {
                        "action": "complete",
                        "collected_data": conversation.collected_data
                    }
            
            return {
                "action": "clarify",
                "question": f"I'm sorry, I didn't quite catch that. {current_question['question']}",
                "stage": conversation.current_stage
            }
    
    def handle_unclear_response(self, call_id: str) -> Dict:
        """
        Handle unclear or failed speech recognition
        
        Args:
            call_id: Call identifier
            
        Returns:
            Dict with retry action
        """
        conversation = self.get_conversation(call_id)
        if not conversation:
            return {"action": "error", "message": "Conversation not found"}
        
        conversation.retry_count += 1
        
        if conversation.retry_count >= settings.MAX_RETRY_ATTEMPTS:
            return {
                "action": "skip_question",
                "message": "Moving to next question after multiple unclear responses"
            }
        
        return {
            "action": "retry",
            "message": "I'm sorry, I couldn't understand that. Could you please repeat?",
            "retry_count": conversation.retry_count
        }
    
    def should_skip_question(
        self, 
        call_id: str, 
        stage: ConversationStage
    ) -> bool:
        """
        Determine if a question should be skipped (e.g., for alumni)
        
        Args:
            call_id: Call identifier
            stage: Conversation stage
            
        Returns:
            bool: True if should skip
        """
        conversation = self.get_conversation(call_id)
        if not conversation:
            return False
        
        # Example: Skip organization question if alumni is unemployed
        if conversation.category == "alumni":
            if stage == ConversationStage.COLLECT_ORGANIZATION:
                employment_status = conversation.collected_data.get("employment_status", "")
                if employment_status.lower() in ["no", "unemployed", "not employed"]:
                    logger.info("Skipping organization question - alumni is unemployed")
                    return True
        
        return False
    
    def get_conversation_summary(self, call_id: str) -> Dict:
        """
        Get summary of conversation
        
        Args:
            call_id: Call identifier
            
        Returns:
            Conversation summary
        """
        conversation = self.get_conversation(call_id)
        if not conversation:
            return {"error": "Conversation not found"}
        
        return {
            "call_id": call_id,
            "category": conversation.category,
            "phone_number": conversation.phone_number,
            "duration": (datetime.utcnow() - conversation.started_at).total_seconds(),
            "collected_data": conversation.collected_data,
            "transcript": conversation.get_transcript(),
            "total_exchanges": len(conversation.conversation_history)
        }


# Global instance
conversation_service = ConversationService()
