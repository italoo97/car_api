# Prerequisites

Before installing and running the Car API, ensure you have the following software and tools installed on your system.

## Required Software

### Python

- **Version:** 3.13 or higher
- **Download:** [python.org](https://www.python.org/downloads/)

Verify installation:
```bash
python --version
# or
python3 --version
```

### Poetry

- **Version:** 2.0.0 or higher
- **Purpose:** Dependency management and packaging
- **Installation:**
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

Verify installation:
```bash
poetry --version
```

### Git

- **Purpose:** Version control
- **Download:** [git-scm.com](https://git-scm.com/downloads)

Verify installation:
```bash
git --version
```

## Recommended Tools

### Code Editor / IDE

| Editor | Extension |
|--------|-----------|
| VS Code | Python, Pylance, Ruff |
| PyCharm | Built-in Python support |
| Vim/Neovim | python-lsp, ruff plugins |

### API Testing Tools

| Tool | Purpose |
|------|---------|
| **Postman** | API testing and documentation |
| **Insomnia** | REST client |
| **curl** | Command-line HTTP client |
| **httpie** | Modern CLI HTTP client |

### Database Tools (Optional)

| Tool | Purpose |
|------|---------|
| **DB Browser for SQLite** | SQLite database management |
| **DBeaver** | Universal database tool |
| **pgAdmin** | PostgreSQL management |

## System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **RAM** | 2 GB | 4 GB |
| **Storage** | 500 MB | 1 GB |
| **OS** | Linux, macOS, Windows 10+ | Linux, macOS |

## Knowledge Requirements

To work effectively with this project, you should have:

- Basic understanding of Python programming
- Familiarity with REST API concepts
- Basic knowledge of SQL and databases
- Understanding of async/await patterns
- Experience with Git version control

## Optional Dependencies

### For Production Deployment

| Tool | Purpose |
|------|---------|
| **Docker** | Containerization |
| **Docker Compose** | Multi-container orchestration |
| **Nginx** | Reverse proxy |
| **Gunicorn/Uvicorn** | ASGI server |

### For CI/CD

| Tool | Purpose |
|------|---------|
| **GitHub Actions** | Automated testing and deployment |
| **GitLab CI** | Continuous integration |

## Environment Verification

Run the following commands to verify your environment:

```bash
# Check Python version
python --version

# Check Poetry version
poetry --version

# Check Git
git --version

# Verify pip is available
pip --version
```

All commands should return version numbers without errors.
