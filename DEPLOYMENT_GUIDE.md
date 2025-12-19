# Message Shortening Bot - Google Cloud AgentEngine Deployment Guide

## Overview

This project demonstrates how to deploy a message shortening bot using Google Cloud's AgentEngine service. The bot takes input messages and returns shortened versions while maintaining the core meaning.

## Architecture

- **Frontend**: None (CLI-based interaction)
- **Backend**: Google Cloud AgentEngine with Gemini 2.0 Flash model
- **Tools**: Custom Python functions for character counting and message shortening
- **Deployment**: Google Cloud Vertex AI with Python 3.12

## Prerequisites

1. **Google Cloud Project** with:
   - AI Platform API enabled
   - Vertex AI API enabled
   - Storage API enabled

2. **IAM Permissions** (your account needs):
   - `roles/aiplatform.admin`
   - `roles/storage.objectAdmin`
   - `roles/owner` or `roles/editor`

3. **Local Development Environment**:
   - Python 3.11 or 3.12 (NOT 3.13+)
   - Poetry package manager
   - Google Cloud CLI

## Setup Instructions

### 1. Clone and Setup Environment

```bash
git clone <repository-url>
cd deploy-adk-agent-engine

# Install dependencies and create virtual environment
poetry install

# Activate virtual environment
source $(poetry env info --path)/bin/activate
```

### 2. Google Cloud Authentication

```bash
# Authenticate with Google Cloud
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
```

### 3. Environment Configuration

Create a `.env` file:

```env
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_CLOUD_STAGING_BUCKET=gs://your-bucket-name
GOOGLE_GENAI_USE_VERTEXAI=TRUE
```

### 4. Deployment

```bash
# Deploy the agent
poetry run deploy-remote --create

# List deployments
poetry run deploy-remote --list

# Create a session
poetry run deploy-remote --create_session --resource_id <resource-id>

# Send a message
poetry run deploy-remote --send --resource_id <resource-id> --session_id <session-id> --message "Your message here"
```

## Key Challenges and Solutions

### 1. Python Version Compatibility ❌ → ✅

**Problem**: Google Cloud AgentEngine only supports Python up to 3.12, but we were using 3.13.

**Error**:
```
ValueError: Unsupported python version: 3.13. AgentEngine only supports ('3.8', '3.9', '3.10', '3.11', '3.12')
```

**Solution**: Update `pyproject.toml`:
```toml
[tool.poetry.dependencies]
python = ">=3.11,<3.13"  # Instead of ">=3.12"
```

### 2. ADK Library Version Mismatch ❌ → ✅

**Problem**: Local ADK version (0.1.0) was incompatible with Google Cloud's deployment version.

**Error**:
```
AttributeError: 'LlmAgent' object has no attribute 'static_instruction'. Did you mean: 'global_instruction'?
```

**Solution**: Upgrade to current ADK version:
```toml
google-adk = ">=1.21.0"  # Instead of "^0.1.0"
```

### 3. Missing Tool Definitions ❌ → ✅

**Problem**: Agent prompt referenced `shorten_message` tool that didn't exist.

**Error**:
```
Contains FunctionTool with name 'shorten_message', but no function was found with that name in the provided 'tools'.
```

**Solution**: Created the missing tool in `adk_short_bot/tools/message_shortener.py`:
```python
def shorten_message(message: str) -> str:
    """Shorten a message while maintaining core meaning."""
    # Implementation logic
```

### 4. IAM Permission Issues ❌ → ✅

**Problem**: Account lacked permissions to create ReasoningEngine resources.

**Error**:
```
PERMISSION_DENIED: The caller does not have permission
```

**Solution**: Grant required IAM roles:
```bash
gcloud projects add-iam-policy-binding PROJECT_ID \
  --member="user:your-email@gmail.com" \
  --role="roles/aiplatform.admin"

gcloud projects add-iam-policy-binding PROJECT_ID \
  --member="user:your-email@gmail.com" \
  --role="roles/storage.objectAdmin"
```

### 5. API Response Field Naming ❌ → ✅

**Problem**: Session response used camelCase fields (userId, appName, lastUpdateTime) but code expected snake_case.

**Solution**: Updated field access in `deployment/remote.py`:
```python
# Before: remote_session['user_id']
# After:  remote_session['userId']
print(f"  User ID: {remote_session['userId']}")
print(f"  App name: {remote_session['appName']}")
print(f"  Last update time: {remote_session['lastUpdateTime']}")
```

## Bot Functionality

The message shortening bot performs these steps:

1. **Count Original Characters**: Uses `count_characters()` tool
2. **Shorten Message**: Uses `shorten_message()` tool to remove filler words
3. **Count New Characters**: Uses `count_characters()` on shortened message
4. **Return Results**: Format:
   ```
   Original Character Count: 41
   New Character Count: 33
   New message: Hey how weekend go? Anything fun?
   ```

## Development Workflow

1. **Local Testing**: Test tools locally before deployment
   ```bash
   poetry run python -c "from adk_short_bot.tools import count_characters, shorten_message; print(count_characters('test')); print(shorten_message('test message'))"
   ```

2. **Deployment**: Deploy changes to Google Cloud
   ```bash
   poetry run deploy-remote --delete --resource_id <old-id>
   poetry run deploy-remote --create
   ```

3. **Create Session**: Start a new session for testing
   ```bash
   poetry run deploy-remote --create_session --resource_id <new-id>
   ```

4. **Test Integration**: Send test messages
   ```bash
   poetry run deploy-remote --send --resource_id <id> --session_id <session-id> --message "Your test message"
   ```

## Troubleshooting

### Common Issues

1. **Python Version Errors**: Ensure you're using Python 3.11 or 3.12
2. **Permission Errors**: Check IAM roles are properly assigned
3. **API Version Errors**: Ensure local and cloud ADK versions match
4. **Tool Not Found**: Verify all tools referenced in prompt are implemented
5. **Response Parsing**: Check field names match API response format

### Debugging Tips

1. **Check Logs**: Always review Google Cloud logs at the provided URL
2. **Test Locally**: Verify tools work before deployment
3. **Use Debug Mode**: The enhanced `send_message` function provides detailed debugging
4. **Verify Environment**: Check `.env` variables are correctly set

## Best Practices

1. **Version Pinning**: Always specify exact versions for critical dependencies
2. **Local Testing**: Test all functionality before deployment
3. **Gradual Changes**: Make one change at a time and test each deployment
4. **Error Handling**: Include comprehensive error handling and logging
5. **Documentation**: Keep API documentation and version compatibility notes

## Files Structure

```
deploy-adk-agent-engine/
├── adk_short_bot/
│   ├── agent.py              # Agent definition
│   ├── prompt.py             # Agent instructions
│   └── tools/
│       ├── __init__.py       # Tool exports
│       ├── character_counter.py  # Character counting tool
│       └── message_shortener.py  # Message shortening tool
├── deployment/
│   └── remote.py             # Deployment and interaction scripts
├── .env                      # Environment variables
├── pyproject.toml            # Dependencies and project config
└── README.md                 # This file
```

## Conclusion

This project demonstrates the complete lifecycle of deploying an AI agent to Google Cloud AgentEngine, from initial setup through troubleshooting and production deployment. The key lessons learned include version compatibility, IAM permissions, and API response handling.