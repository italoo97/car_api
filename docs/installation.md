# Installation

This guide provides step-by-step instructions for installing and setting up the Car API project.

## Step 1: Clone the Repository

```bash
git clone <repository-url>
cd car_api
```

## Step 2: Install Poetry (if not installed)

If you don't have Poetry installed, follow the [Prerequisites](prerequisites.md) guide.

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

Add Poetry to your PATH (if not automatically added):

```bash
# Linux/macOS
export PATH="$HOME/.local/bin:$PATH"

# Add to shell profile for persistence
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc  # or ~/.zshrc
```

## Step 3: Install Project Dependencies

```bash
poetry install
```

This command will:
- Create a virtual environment
- Install all production dependencies
- Install development dependencies (ruff, taskipy)

## Step 4: Configure Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit the `.env` file with your configuration. See [Configuration](configuration.md) for details.

## Step 5: Run Database Migrations

Initialize the database schema:

```bash
poetry run alembic upgrade head
```

## Step 6: Verify Installation

Start the development server:

```bash
poetry run task run
```

The API should start at `http://localhost:8000`.

Test the health check endpoint:

```bash
curl http://localhost:8000/health_check
```

Expected response:
```json
{"status": "ok"}
```

## Available Commands

The project uses `taskipy` for task management. Available commands:

| Command | Description |
|---------|-------------|
| `poetry run task run` | Start development server |
| `poetry run task lint` | Run code linter |
| `poetry run task format` | Format code with ruff |
| `poetry run task docs` | Start documentation server |

## Alternative Installation Methods

### Using pip (Not Recommended)

```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
pip install -e .
```

### Development Mode with Extra Dependencies

```bash
poetry install --with dev
```

## Troubleshooting

### Poetry Installation Issues

```bash
# Reinstall Poetry
curl -sSL https://install.python-poetry.org | python3 - --uninstall
curl -sSL https://install.python-poetry.org | python3 -
```

### Dependency Conflicts

```bash
# Clear Poetry cache
poetry cache clear pypi --all

# Reinstall dependencies
poetry install --no-cache
```

### Database Issues

```bash
# Reset database (development only)
rm car_api.db
poetry run alembic upgrade head
```

## Next Steps

After installation, proceed to:
1. [Configuration](configuration.md) - Set up environment variables
2. [Development](development.md) - Start developing
3. [API Endpoints](api_endpoints.md) - Explore the API
