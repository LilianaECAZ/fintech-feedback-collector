# Security Notes

## Main risks
1. Unauthorized access to customer feedback.
2. Malformed or oversized input causing application errors or resource exhaustion.
3. SQL injection through submitted values.
4. Abuse of the public submission endpoint.
5. Accidental disclosure of API credentials.

## Controls implemented
- Administrative read endpoints require the `X-API-Key` header.
- The API key is read from the `API_KEY` environment variable; it is not committed to the repository.
- Feedback fields are validated, including category allow-list, integer rating range, and message length.
- Database operations use parameterized SQL statements.
- A basic in-memory rate limit allows up to 30 requests per client IP per 60 seconds.
- Errors use a consistent JSON structure and do not expose database exception details.
- The Docker image runs as a non-root user.
- Dependency vulnerabilities are checked by `pip-audit` in CI.

## Limitations
The rate limiter is in-memory and resets when the process restarts; it is suitable for this small demonstration, not a multi-instance production deployment. The API key is a simple demonstration credential; production systems should use managed secrets, key rotation, TLS, and stronger identity/access management. Feedback messages should not contain card numbers, passwords, PINs, or other sensitive payment data.
