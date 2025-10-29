# SecEdu

This repository contains simple teaching tools for learning about email
protocols.

## Simple Mailer

The `simple_mailer.py` script in `src/` demonstrates how to compose an email and
send it through an SMTP server using Python's standard library. It supports both
implicit TLS (SMTPS) and STARTTLS upgrades.

### Requirements

The script only depends on Python 3.10 or newer and uses standard library
modules.

### Usage

```
python -m src.simple_mailer \
    --server smtp.example.com \
    --sender instructor@example.com \
    --recipient learner@example.com \
    --subject "SMTP exercise" \
    --body "This message was sent from the training tool." \
    --username instructor@example.com
```

When a username is supplied you will be prompted for the password unless it is
provided via `--password`. Use `--dry-run` to preview the message without
connecting to the SMTP server. You can also provide a body file with
`--body-file path/to/message.txt`.

By default the script connects using STARTTLS on port 587. Pass `--ssl` to use
implicit TLS (port 465). If neither TLS option is selected it falls back to the
plaintext port 25; this is only recommended when working inside a trusted lab
network.

## Inquiry Page

The `pages/inquiry.html` file provides a simple static inquiry form that can be
hosted on any web server for collecting workshop sign-up requests. The form
asks for the applicant's name, email address, organization, and inquiry details
so that an instructor can follow up. Serve the file directly or embed it within
your existing training portal as needed.

## Security Alert Showcase Page

The `pages/security-alert.html` file dramatizes what a major incident warning
page might look like in a movie. It displays an oversized skull symbol, neon
alert copy, and call-to-action messaging that links trainees back to the
inquiry form. Use the page during workshops to start discussions about proper
communication during real security events.
