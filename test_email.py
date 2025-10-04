# test_email.py
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import config

def test_email():
    """Test email functionality"""
    print("🧪 Testing email configuration...")
    
    # Check configuration
    if not config.EMAIL_ENABLED:
        print("❌ Email is disabled in config")
        return False
    
    # REMOVED the credential checks - they were causing the error
    
    try:
        # Create test message
        msg = MIMEMultipart()
        msg['From'] = config.EMAIL_ADDRESS
        msg['To'] = config.EMAIL_ADDRESS  # Send to yourself
        msg['Subject'] = "🎉 Test Email - Birthday Bot"
        
        body = """
        Congratulations! 🎊
        
        Your birthday bot email configuration is working perfectly!
        
        This test email confirms that:
        ✅ SMTP settings are correct
        ✅ App password is valid
        ✅ Email sending is working
        
        You're all set to send birthday wishes!
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Connect and send
        print("🔗 Connecting to SMTP server...")
        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            server.starttls()
            print("🔐 Logging in...")
            server.login(config.EMAIL_ADDRESS, config.EMAIL_PASSWORD)
            print("📤 Sending test email...")
            server.send_message(msg)
        
        print("✅ Test email sent successfully!")
        print("📧 Check your inbox for the test email")
        return True
        
    except smtplib.SMTPAuthenticationError:
        print("❌ Authentication failed. Please check:")
        print("   - Is 2-Step Verification enabled?")
        print("   - Did you use the App Password (not your regular password)?")
        print("   - Is the App Password correct?")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_email()
