# AURA – Security Guidelines

![Project](https://img.shields.io/badge/Project-AURA-blue)
![Security](https://img.shields.io/badge/Focus-Security-orange)
![Environment](https://img.shields.io/badge/Environment-Local%20Demo-lightgrey)

This document describes security considerations and recommended practices for developing and running AURA.

## Project Security Scope

AURA is a local demo and learning project. It is not designed or certified as a production-ready secure application.

## API Keys and Credentials

- Store provider API keys in local environment configuration.
- Do not hardcode API keys, passwords, or access tokens in source files.
- Do not upload `.env` files containing secrets to GitHub.
- Keep `.env.example` limited to variable names and safe placeholder values.
- Rotate credentials immediately if they are accidentally exposed.

## Local Data

AURA uses local JSON-based conversation persistence.

- Treat conversation files as potentially sensitive user data.
- Avoid sharing conversation files publicly without reviewing their contents.
- Keep local runtime data out of public repositories unless explicitly intended.
- Back up important data securely.

## AI Provider Security

AURA supports multiple AI provider integrations.

- Protect provider credentials.
- Review the data sent to external AI providers.
- Do not submit confidential or personally sensitive information unless the provider and use case are appropriate.
- Check provider-specific privacy and data-retention policies.

## MCP Security Considerations

MCP tools can perform actions on behalf of an AI application.

- Review tool names, descriptions, and input schemas before execution.
- Use trusted MCP servers and inspect their configuration.
- Avoid exposing unnecessary local files, credentials, or system resources to tools.
- Validate tool inputs and handle execution errors.
- Do not assume that a displayed connection state proves an active transport connection.

## Development Recommendations

For future development and deployment:

- Validate user inputs.
- Apply appropriate access controls before exposing the application to other users.
- Restrict network access and tool permissions.
- Avoid logging secrets or sensitive conversation content.
- Keep dependencies updated.
- Add security-focused tests for sensitive functionality.

## Important Limitations

AURA is a learning demonstration. The documentation does not claim that production-grade authentication, authorization, encryption, auditing, or security certification has been implemented.

## Responsible Use

Use AURA in a controlled development environment. Do not expose the application, credentials, or unrestricted tool execution to untrusted users.
