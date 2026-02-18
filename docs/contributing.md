# Contributing

Thank you for your interest in contributing to the Car API project! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
- [Pull Request Guidelines](#pull-request-guidelines)
- [Coding Standards](#coding-standards)
- [Commit Guidelines](#commit-guidelines)
- [Reporting Issues](#reporting-issues)

---

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inspiring community for all. Please be respectful and constructive in your interactions.

### Expected Behavior

- Be respectful and inclusive
- Accept constructive criticism
- Focus on what is best for the community
- Show empathy towards others

### Unacceptable Behavior

- Harassment or discrimination
- Trolling or insulting comments
- Publishing others' private information
- Other unethical conduct

---

## Getting Started

### 1. Fork the Repository

```bash
# Click "Fork" on GitHub, then clone your fork
git clone https://github.com/your-username/car_api.git
cd car_api
```

### 2. Set Up Development Environment

```bash
# Install Python 3.13+
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Configure environment
cp .env.example .env

# Create branch
git checkout -b feature/your-feature-name
```

### 3. Make Changes

```bash
# Edit files
# Run linter
poetry run task lint

# Run tests
poetry run pytest

# Format code
poetry run task format
```

---

## How to Contribute

### Report Bugs

1. Check existing issues
2. Use the bug report template
3. Include reproduction steps
4. Add environment details

### Suggest Features

1. Check existing feature requests
2. Describe the feature
3. Explain the use case
4. Discuss potential implementation

### Submit Code

1. Fork the repository
2. Create a branch
3. Make changes
4. Write tests
5. Submit pull request

---

## Pull Request Guidelines

### Before Submitting

- [ ] Code follows style guidelines
- [ ] Tests are included
- [ ] Documentation is updated
- [ ] Linting passes
- [ ] No sensitive data exposed

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
Describe testing performed

## Checklist
- [ ] My code follows the style guidelines
- [ ] I have performed a self-review
- [ ] I have added tests
- [ ] New and existing tests pass
```

### Review Process

```mermaid
flowchart LR
    Submit[Submit PR] --> Check[Automated Checks]
    Check -->|Pass| Review[Code Review]
    Check -->|Fail| Fix[Fix Issues]
    Fix --> Check
    Review -->|Approved| Merge[Merge]
    Review -->|Changes Requested| Fix
```

---

## Coding Standards

### Python Style

Follow PEP 8 and project conventions:

```python
# Use type hints
def get_user(user_id: int) -> Optional[User]:
    pass

# Use docstrings
def create_car(data: CarSchema) -> Car:
    """
    Create a new car in the database.
    
    Args:
        data: Car schema with creation data
    
    Returns:
        The created Car object
    """
    pass

# Use single quotes
message = 'Hello, World!'

# Max line length: 79 characters
```

### Testing Standards

```python
# Test naming
def test_<function>_<scenario>_<result>():
    pass

# Example
def test_create_user_with_valid_data_returns_201():
    pass

# Use AAA pattern
def test_example():
    # Arrange
    data = {...}
    
    # Act
    result = function(data)
    
    # Assert
    assert result == expected
```

---

## Commit Guidelines

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

| Type | Description |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation |
| `style` | Formatting |
| `refactor` | Code restructuring |
| `test` | Tests |
| `chore` | Maintenance |

### Examples

```bash
# Good commits
git commit -m "feat(auth): add password reset functionality"
git commit -m "fix(users): resolve pagination bug in list endpoint"
git commit -m "docs: update installation instructions"
git commit -m "refactor(cars): simplify ownership verification"
git commit -m "test: add integration tests for brands API"

# Bad commits
git commit -m "fix stuff"
git commit -m "WIP"
git commit -m "asdfasdf"
```

### Branch Naming

```
feature/<description>
fix/<description>
hotfix/<description>
docs/<description>
test/<description>
```

---

## Reporting Issues

### Bug Report Template

```markdown
## Bug Description
Clear description of the bug

## Reproduction Steps
1. Step 1
2. Step 2
3. Step 3

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- Python version: 3.13
- OS: Ubuntu 22.04
- Database: SQLite

## Additional Context
Screenshots, logs, etc.
```

### Feature Request Template

```markdown
## Feature Description
What feature do you want?

## Use Case
Why is this feature needed?

## Proposed Solution
How should it work?

## Alternatives
Other solutions considered

## Additional Context
Any other information
```

---

## Development Workflow

```mermaid
flowchart TD
    Start[Start] --> Fork[Fork Repository]
    Fork --> Clone[Clone Fork]
    Clone --> Branch[Create Branch]
    Branch --> Code[Make Changes]
    Code --> Test[Run Tests]
    Test -->|Fail| Fix[Fix Issues]
    Fix --> Test
    Test -->|Pass| Commit[Commit Changes]
    Commit --> Push[Push to Fork]
    Push --> PR[Create Pull Request]
    PR --> Review[Code Review]
    Review -->|Changes| Revise[Make Revisions]
    Revise --> Review
    Review -->|Approved| Merge[Merge to Main]
    Merge --> End[End]
```

---

## Questions?

Feel free to:
- Open an issue for questions
- Contact the maintainers
- Check existing documentation

---

## Recognition

Contributors will be recognized in:
- README.md
- Release notes
- Project documentation

Thank you for contributing to Car API!
