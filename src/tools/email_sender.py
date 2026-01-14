"""SMTP Email Sender for sending generated emails."""

import os
import ssl
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, Tuple
from dataclasses import dataclass


@dataclass
class SMTPConfig:
    """SMTP configuration from environment variables."""
    host: str
    port: int
    username: str
    password: str
    from_name: str
    from_email: str
    
    @classmethod
    def from_env(cls) -> Optional["SMTPConfig"]:
        """Load SMTP config from environment variables."""
        host = os.getenv("SMTP_HOST")
        port = os.getenv("SMTP_PORT")
        username = os.getenv("SMTP_USERNAME")
        password = os.getenv("SMTP_PASSWORD")
        from_name = os.getenv("SMTP_FROM_NAME", "Mirakl BDR")
        from_email = os.getenv("SMTP_FROM_EMAIL")
        
        if not all([host, port, username, password, from_email]):
            return None
        
        return cls(
            host=host,
            port=int(port),
            username=username,
            password=password,
            from_name=from_name,
            from_email=from_email
        )
    
    def is_configured(self) -> bool:
        """Check if SMTP is properly configured."""
        return all([
            self.host,
            self.port,
            self.username,
            self.password and self.password != "your-app-password",
            self.from_email
        ])


def parse_email_content(email_text: str) -> Tuple[str, str]:
    """
    Parse email content to extract subject and body.
    
    Args:
        email_text: Full email text with subject line
        
    Returns:
        Tuple of (subject, body)
    """
    lines = email_text.strip().split('\n')
    subject = ""
    body_start = 0
    
    for i, line in enumerate(lines):
        if line.lower().startswith('subject:'):
            subject = line.replace('Subject:', '').replace('subject:', '').strip()
            body_start = i + 1
            break
    
    # Skip empty lines after subject
    while body_start < len(lines) and not lines[body_start].strip():
        body_start += 1
    
    body = '\n'.join(lines[body_start:]).strip()
    
    return subject, body


def send_email(
    to_email: str,
    to_name: str,
    email_content: str,
    config: Optional[SMTPConfig] = None
) -> Tuple[bool, str]:
    """
    Send an email via SMTP.
    
    Args:
        to_email: Recipient email address
        to_name: Recipient name
        email_content: Full email content (with subject line)
        config: SMTP configuration (loads from env if not provided)
        
    Returns:
        Tuple of (success, message)
    """
    if config is None:
        config = SMTPConfig.from_env()
    
    if config is None:
        return False, "SMTP not configured. Please add SMTP credentials to .env file."
    
    if not config.is_configured():
        return False, "SMTP credentials incomplete. Please check your .env file."
    
    try:
        # Parse email content
        subject, body = parse_email_content(email_content)
        
        if not subject:
            subject = f"Partnership Opportunity for {to_name}"
        
        # Replace placeholder in body
        body = body.replace("[Executive's Name]", to_name)
        body = body.replace("[Name]", to_name)
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"{config.from_name} <{config.from_email}>"
        msg['To'] = f"{to_name} <{to_email}>"
        
        # Plain text version
        text_part = MIMEText(body, 'plain', 'utf-8')
        msg.attach(text_part)
        
        # HTML version (basic formatting)
        html_body = body.replace('\n\n', '</p><p>').replace('\n', '<br>')
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <p>{html_body}</p>
        </body>
        </html>
        """
        html_part = MIMEText(html_content, 'html', 'utf-8')
        msg.attach(html_part)
        
        # Send email - handle both SSL (465) and TLS (587) ports
        if config.port == 465:
            # SSL connection
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(config.host, config.port, context=context) as server:
                server.login(config.username, config.password)
                server.send_message(msg)
        else:
            # TLS connection (port 587 or others)
            with smtplib.SMTP(config.host, config.port, timeout=30) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(config.username, config.password)
                server.send_message(msg)
        
        return True, f"✅ Email sent successfully to {to_email}"
        
    except smtplib.SMTPAuthenticationError as e:
        return False, f"SMTP authentication failed. Check your username and App Password. Error: {str(e)}"
    except smtplib.SMTPException as e:
        return False, f"SMTP error: {str(e)}"
    except Exception as e:
        return False, f"Error sending email: {str(e)}"


def test_smtp_connection(config: Optional[SMTPConfig] = None) -> Tuple[bool, str]:
    """Test SMTP connection without sending an email."""
    if config is None:
        config = SMTPConfig.from_env()
    
    if config is None:
        return False, "SMTP not configured"
    
    try:
        if config.port == 465:
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(config.host, config.port, context=context) as server:
                server.login(config.username, config.password)
        else:
            with smtplib.SMTP(config.host, config.port, timeout=30) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(config.username, config.password)
        return True, "SMTP connection successful"
    except Exception as e:
        return False, f"Connection failed: {str(e)}"
