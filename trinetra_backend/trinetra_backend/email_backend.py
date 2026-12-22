import os
import requests
from django.core.mail.backends.base import BaseEmailBackend

class BrevoBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        key = os.environ.get('BREVO_API_KEY')
        sender = os.environ.get('EMAIL_FROM')
        if not key or not sender:
            raise RuntimeError('Email service is not configured.')
        for message in email_messages:
            payload = {'sender': {'email': sender, 'name': 'Trinetra'},
                       'to': [{'email': email} for email in message.to],
                       'subject': message.subject, 'textContent': message.body}
            for alternative in getattr(message, 'alternatives', []):
                if alternative[1] == 'text/html':
                    payload['htmlContent'] = alternative[0]
            response = requests.post('https://api.brevo.com/v3/smtp/email',
                headers={'api-key': key}, json=payload, timeout=10)
            response.raise_for_status()
        return len(email_messages)
