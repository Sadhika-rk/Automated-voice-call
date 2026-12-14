"""
Tests for Conversation Service
Member 1: Conversation Controller
"""

import pytest
from app.services.conversation_service import ConversationService, ConversationStage


@pytest.fixture
def conversation_service():
    """Fixture for ConversationService"""
    return ConversationService()


def test_create_conversation(conversation_service):
    """Test conversation creation"""
    conversation = conversation_service.create_conversation(
        call_id="test_call_123",
        category="admission",
        phone_number="+919876543210"
    )
    
    assert conversation.call_id == "test_call_123"
    assert conversation.category == "admission"
    assert conversation.phone_number == "+919876543210"
    assert conversation.current_stage == ConversationStage.GREETING


def test_get_conversation(conversation_service):
    """Test retrieving a conversation"""
    conversation_service.create_conversation(
        call_id="test_call_123",
        category="admission",
        phone_number="+919876543210"
    )
    
    retrieved = conversation_service.get_conversation("test_call_123")
    assert retrieved is not None
    assert retrieved.call_id == "test_call_123"


def test_get_first_question_admission(conversation_service):
    """Test getting first question for admission"""
    question = conversation_service.get_first_question("admission")
    
    assert question is not None
    assert "question" in question
    assert "field" in question
    assert question["stage"] == ConversationStage.COLLECT_NAME


def test_get_first_question_alumni(conversation_service):
    """Test getting first question for alumni"""
    question = conversation_service.get_first_question("alumni")
    
    assert question is not None
    assert "question" in question
    assert question["stage"] == ConversationStage.COLLECT_NAME


def test_process_response_with_entity(conversation_service):
    """Test processing response with valid entity"""
    conversation = conversation_service.create_conversation(
        call_id="test_call_123",
        category="admission",
        phone_number="+919876543210"
    )
    conversation.update_stage(ConversationStage.COLLECT_RANK)
    
    result = conversation_service.process_response(
        call_id="test_call_123",
        response_text="My rank is 2500",
        entities={"entrance_rank": 2500},
        is_question=False
    )
    
    assert result["action"] == "ask_question"
    assert conversation.collected_data.get("entrance_rank") == 2500


def test_process_response_question(conversation_service):
    """Test processing user question"""
    conversation = conversation_service.create_conversation(
        call_id="test_call_123",
        category="admission",
        phone_number="+919876543210"
    )
    
    result = conversation_service.process_response(
        call_id="test_call_123",
        response_text="What is the fee?",
        entities={},
        is_question=True
    )
    
    assert result["action"] == "answer_question"
    assert "question" in result


def test_add_conversation_exchange(conversation_service):
    """Test adding conversation exchange"""
    conversation = conversation_service.create_conversation(
        call_id="test_call_123",
        category="admission",
        phone_number="+919876543210"
    )
    
    conversation.add_exchange("system", "Hello")
    conversation.add_exchange("user", "Hi")
    
    assert len(conversation.conversation_history) == 2
    assert conversation.conversation_history[0]["speaker"] == "system"
    assert conversation.conversation_history[1]["speaker"] == "user"


def test_get_conversation_summary(conversation_service):
    """Test getting conversation summary"""
    conversation = conversation_service.create_conversation(
        call_id="test_call_123",
        category="admission",
        phone_number="+919876543210"
    )
    conversation.add_data("rank", 2500)
    
    summary = conversation_service.get_conversation_summary("test_call_123")
    
    assert summary["call_id"] == "test_call_123"
    assert summary["category"] == "admission"
    assert "duration" in summary
    assert summary["collected_data"]["rank"] == 2500


def test_remove_conversation(conversation_service):
    """Test removing a conversation"""
    conversation_service.create_conversation(
        call_id="test_call_123",
        category="admission",
        phone_number="+919876543210"
    )
    
    conversation_service.remove_conversation("test_call_123")
    
    assert conversation_service.get_conversation("test_call_123") is None
