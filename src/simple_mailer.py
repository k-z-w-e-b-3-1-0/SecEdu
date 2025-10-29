"""Simple SMTP mail sending utility for educational use.

This module provides a command-line program that can send an email through
an SMTP server. It intentionally keeps the feature set small to make it easy to
trace how each part of the SMTP conversation is configured.
"""

from __future__ import annotations

import argparse
import getpass
import smtplib
import ssl
import sys
from email.message import EmailMessage
from pathlib import Path
from typing import Iterable


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the CLI program."""

    parser = argparse.ArgumentParser(
        description=(
            "Send an email using SMTP. This tool is designed for learning how "
            "SMTP authentication and message creation works."
        )
    )
    parser.add_argument(
        "--server",
        required=True,
        help="Hostname or IP address of the SMTP server.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help=(
            "SMTP port to connect to. Defaults to 465 when --ssl is set and 587 "
            "when using STARTTLS."
        ),
    )
    parser.add_argument(
        "--ssl",
        action="store_true",
        help="Use implicit SSL/TLS (suitable for servers listening on port 465).",
    )
    parser.add_argument(
        "--starttls",
        action="store_true",
        help="Upgrade the connection to TLS using STARTTLS (default behaviour).",
    )
    parser.add_argument(
        "--username",
        help="Username for SMTP authentication. If omitted, no login is attempted.",
    )
    parser.add_argument(
        "--password",
        help="Password for SMTP authentication. If omitted, you will be prompted when required.",
    )
    parser.add_argument(
        "--subject",
        default="(no subject)",
        help="Subject line for the email.",
    )
    parser.add_argument(
        "--sender",
        required=True,
        help="Email address of the sender (From header).",
    )
    parser.add_argument(
        "--recipient",
        "-r",
        action="append",
        dest="recipients",
        required=True,
        metavar="EMAIL",
        help="Recipient email address. Repeat for multiple recipients.",
    )
    parser.add_argument(
        "--body",
        help="Plain text body for the email. Use --body-file to read from a file.",
    )
    parser.add_argument(
        "--body-file",
        type=Path,
        help="Path to a text file containing the email body.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Build the message and show the SMTP actions without sending.",
    )
    return parser


def load_body(body_argument: str | None, body_file: Path | None) -> str:
    """Load the email body from either a direct argument or a file."""

    if body_argument and body_file:
        raise ValueError("Use either --body or --body-file, not both.")

    if body_file:
        return body_file.read_text(encoding="utf-8")

    if body_argument:
        return body_argument

    print("Enter the email body. Finish with EOF (Ctrl-D on Unix, Ctrl-Z on Windows).")
    return sys.stdin.read()


def build_message(sender: str, recipients: Iterable[str], subject: str, body: str) -> EmailMessage:
    """Construct an EmailMessage object with the provided content."""

    message = EmailMessage()
    message["From"] = sender
    message["To"] = ", ".join(recipients)
    message["Subject"] = subject
    message.set_content(body)
    return message


def choose_port(port: int | None, use_ssl: bool, use_starttls: bool) -> int:
    """Determine which SMTP port to use based on the provided flags."""

    if port is not None:
        return port

    if use_ssl:
        return 465

    if use_starttls:
        return 587

    # Fallback to the standard non-encrypted SMTP port.
    return 25


def send_email(
    server: str,
    port: int,
    use_ssl: bool,
    use_starttls: bool,
    username: str | None,
    password: str | None,
    message: EmailMessage,
    dry_run: bool = False,
) -> None:
    """Send the email using the requested SMTP connection strategy."""

    if dry_run:
        print("--- Dry Run ---")
        print(f"Server: {server}:{port}")
        print(f"SSL: {use_ssl}")
        print(f"STARTTLS: {use_starttls}")
        print(f"Login: {'yes' if username else 'no'}")
        print("Message preview:\n")
        print(message)
        return

    smtp_client: smtplib.SMTP | smtplib.SMTP_SSL
    if use_ssl:
        context = ssl.create_default_context()
        smtp_client = smtplib.SMTP_SSL(server, port, context=context)
    else:
        smtp_client = smtplib.SMTP(server, port)

    with smtp_client as client:
        client.ehlo()
        if use_starttls and not use_ssl:
            context = ssl.create_default_context()
            client.starttls(context=context)
            client.ehlo()

        if username:
            if password is None:
                password = getpass.getpass(prompt="SMTP password: ")
            client.login(username, password)

        client.send_message(message)
        print("Message sent successfully.")


def main(argv: list[str] | None = None) -> int:
    """Entry point for the command-line utility."""

    parser = build_parser()
    args = parser.parse_args(argv)

    use_starttls = args.starttls or not args.ssl
    try:
        body = load_body(args.body, args.body_file)
        message = build_message(args.sender, args.recipients, args.subject, body)
        port = choose_port(args.port, args.ssl, use_starttls)
        send_email(
            server=args.server,
            port=port,
            use_ssl=args.ssl,
            use_starttls=use_starttls,
            username=args.username,
            password=args.password,
            message=message,
            dry_run=args.dry_run,
        )
    except (OSError, smtplib.SMTPException) as error:
        parser.exit(1, f"Failed to send message: {error}\n")
    except ValueError as error:
        parser.exit(2, f"Configuration error: {error}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
