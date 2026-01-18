📘 API Documentation
📌 Overview

This document describes the available API endpoints, request/response formats, authentication requirements, and error handling guidelines.

🌐 Base URL
https://api.example.com/v1

🔐 Authentication

Most endpoints require authentication using an API key.

Header Format
Authorization: Bearer <API_KEY>

📡 Endpoints
🔹 GET /health

Checks API availability.

Request
GET /health

Response
{
  "status": "ok",
  "timestamp": "2024-01-15T18:30:00Z"
}

🔹 GET /articles

Retrieve a list of articles.

Query Parameters

Name	Type	Description
category	string	Filter by category
limit	integer	Number of results
offset	integer	Pagination offset
{
  "total": 5,
  "articles": []
}

🔹 GET /articles/{id}

Retrieve a single article by ID.

Response
{
  "id": 1,
  "title": "Sample Article",
  "status": "published"
}

⚠️ Error Handling
Code	Meaning
400	Bad Request
401	Unauthorized
404	Not Found
500	Internal Server Error

Error Response Format
{
  "error": "Invalid request",
  "code": 400
}

📄 Rate Limiting

100 requests per minute per API key

Exceeding the limit returns 429 Too Many Requests

🧪 Versioning

API version included in the URL (/v1)

Breaking changes result in a new version

🛠️ Support

For issues or questions, contact:
support@example.com

