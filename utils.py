from config import Config
import logging, threading, traceback, sib_api_v3_sdk, cloudinary, cloudinary.uploader
from sib_api_v3_sdk.rest import ApiException
from flask import current_app

cloudinary.config(
    cloud_name=Config.CLOUD_NAME,
    api_key=Config.CLOUD_API_KEY,
    api_secret=Config.CLOUD_API_SECRET
)

def upload_to_imgbb(file):
    result = cloudinary.uploader.upload(file)
    return result['secure_url']

def _send_async_email(app, recipient, subject, body, html=False):
    """Helper function to send emails via Brevo API asynchronously."""
    with app.app_context():
        try:
            configuration = sib_api_v3_sdk.Configuration()
            configuration.api_key["api-key"] = app.config["BREVO_API_KEY"]
            api_instance = sib_api_v3_sdk.TransactionalEmailsApi(sib_api_v3_sdk.ApiClient(configuration))
            sender = {
                "name": app.config["BREVO_SENDER_NAME"],
                "email": app.config["BREVO_SENDER_EMAIL"],
            }
            send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
                to=[{"email": r} for r in recipient],
                subject=subject,
                sender=sender,
                html_content=body if html else f"<p>{body}</p>",
                text_content=None if html else body,
            )
            api_instance.send_transac_email(send_smtp_email)
            logging.info(f"Brevo email sent to {recipient}")
            print(f"Brevo email sent to {recipient}")
        except ApiException as e:
            logging.error(f"Brevo API error: {e}\n{traceback.format_exc()}")
            print(f"Brevo API error: {e}\n{traceback.format_exc()}")

def sendMail(recipient, subject, body):
    """Send plain-text email asynchronously via Brevo API."""
    if not isinstance(recipient, list):
        recipient = [recipient]
    app = current_app._get_current_object()
    threading.Thread(target=_send_async_email,args=(app, recipient, subject, body, False),daemon=True,).start()

def sendMailhtml1(recipient, subject, html_body):
    """Send HTML email asynchronously via Brevo API."""
    if not isinstance(recipient, list):
        recipient = [recipient]
    app = current_app._get_current_object()
    threading.Thread(target=_send_async_email,args=(app, recipient, subject, html_body, True),daemon=True,).start()

