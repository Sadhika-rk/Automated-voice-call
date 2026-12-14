# Contributing to Voice Call Automation System

Thank you for contributing to our B.Tech final year project!

## Team Members

| Member | Module | Branch |
|--------|--------|--------|
| Member 1 | Voice Calling & Integration | `feature/voice-calling` |
| Member 2 | Speech Recognition & NLP | `feature/speech-nlp` |
| Member 3 | Knowledge Base & QA | `feature/knowledge-base` |
| Member 4 | Database & Response Management | `feature/database-management` |

## Getting Started

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Automated-voice-call
   ```

2. **Create your feature branch**
   ```bash
   git checkout develop
   git checkout -b feature/your-module-name
   ```

3. **Setup your environment**
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

## Development Workflow

### 1. Before Starting Work

```bash
# Update your branch with latest changes
git checkout develop
git pull origin develop
git checkout feature/your-module-name
git merge develop
```

### 2. Making Changes

- Write clean, readable code
- Follow Python PEP 8 style guide
- Add docstrings to all functions
- Write unit tests for new features
- Update documentation

### 3. Committing Changes

Use conventional commit messages:

```bash
# Format: type(scope): message

# Types:
feat: Add new feature
fix: Fix a bug
docs: Documentation changes
test: Add or update tests
refactor: Code refactoring
style: Code style changes (formatting)
chore: Build/config changes
```

**Examples:**
```bash
git commit -m "feat(speech): add speech recognition endpoint"
git commit -m "fix(conversation): handle empty responses"
git commit -m "docs(api): update API contracts"
git commit -m "test(voice): add phone validation tests"
```

### 4. Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test file
pytest tests/test_voice_service.py -v
```

### 5. Code Quality Checks

```bash
# Format code
black app/

# Check style
flake8 app/

# Type checking (optional)
mypy app/
```

### 6. Push Your Changes

```bash
# Push to your branch
git push origin feature/your-module-name
```

### 7. Create Pull Request

1. Go to GitHub repository
2. Click "New Pull Request"
3. Base: `develop` ← Compare: `feature/your-module-name`
4. Fill in PR template:
   - What changes were made
   - Why these changes were needed
   - How to test
   - Screenshots (if UI changes)
5. Request review from team leader (Member 1)
6. Address review comments
7. Wait for approval and merge

## Code Style Guidelines

### Python

```python
# Good: Clear function name, docstring, type hints
def validate_phone_number(phone: str) -> tuple[bool, str]:
    """
    Validate phone number format.
    
    Args:
        phone: Phone number to validate
        
    Returns:
        Tuple of (is_valid, formatted_number or error_message)
    """
    # Implementation
    pass

# Bad: No docstring, unclear naming
def val_ph(p):
    # Implementation
    pass
```

### File Organization

```
module/
├── __init__.py
├── service.py      # Main service logic
├── models.py       # Data models
├── schemas.py      # Pydantic schemas
└── utils.py        # Helper functions
```

### Import Order

```python
# 1. Standard library
import os
from datetime import datetime

# 2. Third-party
from fastapi import APIRouter
from pydantic import BaseModel

# 3. Local
from app.config.settings import settings
from app.services.voice_service import voice_service
```

## API Development Guidelines

### Endpoint Structure

```python
@router.post("/resource/action", response_model=ResponseModel)
async def endpoint_name(request: RequestModel):
    """
    Brief description of what this endpoint does.
    
    - **param1**: Description
    - **param2**: Description
    
    Returns description
    """
    try:
        # Implementation
        return ResponseModel(success=True, data=result)
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
```

### Response Format

```json
{
  "success": true,
  "data": { ... },
  "message": "Operation successful",
  "timestamp": "2026-12-14T10:30:00Z"
}
```

### Error Format

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": { ... }
  },
  "timestamp": "2026-12-14T10:30:00Z"
}
```

## Testing Guidelines

### Test Structure

```python
def test_feature_name():
    """Test description"""
    # Arrange
    input_data = {...}
    
    # Act
    result = function(input_data)
    
    # Assert
    assert result == expected_value
```

### Test Coverage

- Aim for >80% code coverage
- Test happy paths
- Test error cases
- Test edge cases
- Test integration points

## Documentation Guidelines

### Code Documentation

```python
class ServiceName:
    """
    Brief description of the service.
    
    This service handles...
    
    Attributes:
        attribute1: Description
        attribute2: Description
    """
    
    def method_name(self, param1: str) -> dict:
        """
        Brief description of method.
        
        Args:
            param1: Description
            
        Returns:
            Description of return value
            
        Raises:
            ExceptionType: When this happens
        """
        pass
```

### API Documentation

Update `docs/api_contracts.md` when:
- Adding new endpoints
- Changing request/response format
- Modifying error codes
- Updating authentication

## Integration Guidelines

### Before Integration

1. Ensure your API follows the contract in `docs/api_contracts.md`
2. Test your endpoints with sample data
3. Provide mock/stub endpoints for testing
4. Document any deviations from the original plan

### Integration Testing

```python
# Test integration with other member's API
@pytest.mark.integration
async def test_member2_integration():
    """Test integration with Member 2's speech API"""
    result = await integration_service.recognize_speech(...)
    assert result["success"] is True
```

## Common Issues & Solutions

### Issue: Import Errors

```bash
# Ensure virtual environment is activated
venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Port Already in Use

```powershell
# Windows: Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Issue: Merge Conflicts

```bash
# Update your branch
git checkout develop
git pull origin develop
git checkout feature/your-branch
git merge develop

# Resolve conflicts in editor
# Then commit
git add .
git commit -m "chore: resolve merge conflicts"
```

## Code Review Checklist

### For Author (Before Creating PR)

- [ ] Code follows style guidelines
- [ ] All tests pass locally
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] No debug code or print statements
- [ ] No commented-out code
- [ ] Branch is up to date with develop
- [ ] Meaningful commit messages

### For Reviewer

- [ ] Code is readable and maintainable
- [ ] Logic is correct and efficient
- [ ] Error handling is appropriate
- [ ] Tests adequately cover changes
- [ ] API follows agreed contracts
- [ ] Documentation is clear
- [ ] No security issues
- [ ] Performance is acceptable

## Communication

### Daily Standup (Async)

Post in team chat:
```
Yesterday: Implemented speech recognition API
Today: Working on intent classification
Blockers: Need sample audio files
```

### Questions

1. Check documentation first
2. Search existing issues
3. Ask in team chat
4. Create GitHub issue if unresolved

### Meetings

- **Weekly sync**: Monday 10:00 AM
- **Integration testing**: Friday 2:00 PM
- **Ad-hoc**: Schedule when needed

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Python Style Guide (PEP 8)](https://pep8.org/)
- [Conventional Commits](https://www.conventionalcommits.org/)
- [Git Best Practices](https://git-scm.com/book/en/v2)

## Questions?

Contact:
- **Team Leader**: Member 1
- **GitHub Issues**: For bugs and features
- **Team Chat**: For quick questions

---

Thank you for contributing! 🚀

**Last Updated**: December 2026
