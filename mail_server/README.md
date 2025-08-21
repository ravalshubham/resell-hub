ResellHub Mail Server

This folder contains a small Express + Nodemailer server used to send newsletter and contact emails.

Quick start

1. Copy `.env.example` to `.env` and fill in your SMTP credentials.

2. Install dependencies:

   npm install

3. Run the server:

   node server.js

Endpoints

POST /send-email
Request JSON: { to, subject, message }
Response: { success: boolean, message: string }

Notes

- Use an SMTP app password for Gmail (recommended) instead of your main account password.
- Do not commit real credentials to source control.
