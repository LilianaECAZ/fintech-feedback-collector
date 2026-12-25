# Service Level Objectives (SLOs)

This project defines two targets for a small demonstration service:

1. **Availability:** at least 99.0% successful health checks over a calendar month.
2. **Response time:** 95% of successful API requests should complete within 500 ms under light demonstration load.

These targets are intentionally modest because the service uses a single Flask process and SQLite database and is not deployed as a production high-availability system. The health endpoint checks database connectivity. Response-time measurement can be performed with a basic HTTP load-testing tool during evaluation.
