const express = require("express");
const nodemailer = require("nodemailer");
const cors = require("cors");
require('dotenv').config();

const app = express();
app.use(cors());
// limit body size and always parse JSON
app.use(express.json({ limit: '1mb' }));

// simple request logger
app.use((req, res, next) => {
  console.log(new Date().toISOString(), req.method, req.url);
  next();
});

const PORT = process.env.PORT || 5000;

app.get('/', (req, res) => res.send('rvlmail backend'));


app.post("/send-email", async (req, res) => {
  console.log('/send-email called with body:', req.body);
  const { to, subject, message } = req.body;

  if (!to || !subject || !message) {
    return res.status(400).json({ success: false, message: 'Missing to/subject/message' });
  }

  // If SMTP credentials are not provided, either simulate send in dev
  // (so local testing doesn't fail) or return a clear error in production.
  const missingCreds = !process.env.EMAIL_USER || !process.env.EMAIL_PASS;
  const allowFake = process.env.FORCE_FAKE_MAILER === 'true' || process.env.NODE_ENV !== 'production';
  if (missingCreds) {
    if (allowFake) {
      console.warn('Mailer credentials missing — simulating email send (dev mode).');
      console.log(`Simulated send -> to: ${to}, subject: ${subject}`);
      return res.json({ success: true, message: 'Simulated email sent (dev mode).' });
    }
    return res.status(500).json({ success: false, message: 'Server misconfigured: EMAIL_USER and EMAIL_PASS must be set.' });
  }

  try {
    // configure transporter with explicit SMTP settings for Gmail (or other SMTP) using env vars
    let transporter = nodemailer.createTransport({
      host: process.env.SMTP_HOST || 'smtp.gmail.com',
      port: process.env.SMTP_PORT ? parseInt(process.env.SMTP_PORT, 10) : 465,
      secure: process.env.SMTP_SECURE ? process.env.SMTP_SECURE === 'true' : true,
      auth: {
        user: process.env.EMAIL_USER,
        pass: process.env.EMAIL_PASS,
      },
      tls: {
        // do not fail on invalid certs (optional)
        rejectUnauthorized: false,
      },
    });

    // verify connection configuration
    await transporter.verify();

    // send mail
   const info = await transporter.sendMail({
  from: `"ResellHub" <${process.env.EMAIL_USER}>`,
  to,
  subject,
  text: message,
  html: `<p>${message}</p>`,
});

console.log("SMTP Response:", info);


    console.log('Email sent:', info.messageId);
    res.json({ success: true, message: "✅ Email sent successfully!" });
  } catch (error) {
    console.error("❌ Error sending email:", error && error.stack ? error.stack : error);
    // include the error message to help debugging (don't leak secrets in production)
    res.status(500).json({ success: false, message: "Email failed to send", error: String(error && error.message ? error.message : error) });
  }
});


// Start server
app.listen(PORT, () => console.log(`🚀 Backend running on port ${PORT}`));

// global error handler
process.on('uncaughtException', (err) => {
  console.error('uncaughtException', err && err.stack ? err.stack : err);
});
process.on('unhandledRejection', (reason) => {
  console.error('unhandledRejection', reason && reason.stack ? reason.stack : reason);
});
