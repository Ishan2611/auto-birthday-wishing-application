import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import time
import config

def read_contacts():
    """Read contacts from Excel file"""
    try:
        df = pd.read_excel('contacts.xlsx')
        print(f"✅ Successfully read {len(df)} contacts from Excel file")
        
        # Convert birthday column to datetime
        df['birthday'] = pd.to_datetime(df['birthday'], errors='coerce')
        
        # Check for missing emails
        missing_emails = df['email'].isna().sum()
        if missing_emails > 0:
            print(f"⚠️  Warning: {missing_emails} contacts are missing email addresses")
            
        return df
        
    except FileNotFoundError:
        print("❌ Error: contacts.xlsx file not found")
        return pd.DataFrame()
    except Exception as e:
        print(f"❌ Error reading contacts: {e}")
        return pd.DataFrame()

def check_birthdays(df):
    """Check which contacts have birthdays today"""
    today = datetime.now().date()
    print(f"📅 Checking birthdays for: {today}")
    
    birthdays_today = []
    
    for index, row in df.iterrows():
        if pd.notna(row['birthday']):
            birthday_date = row['birthday'].date()
            
            # Check if birthday is today
            if birthday_date.month == today.month and birthday_date.day == today.day:
                contact_info = {
                    'name': row['name'],
                    'email': row['email'] if 'email' in row and pd.notna(row['email']) else None,
                    'birthday': birthday_date
                }
                birthdays_today.append(contact_info)
                print(f"🎂 Found birthday: {row['name']} ({birthday_date})")
    
    return birthdays_today

def send_email(email, name, message):
    """Send birthday email via SMTP"""
    try:
        if not config.EMAIL_ENABLED:
            print("❌ Email sending is disabled in config")
            return False
            
        if not email:
            print("❌ No email address provided")
            return False
            
        # Create email message
        msg = MIMEMultipart()
        msg['From'] = config.EMAIL_ADDRESS
        msg['To'] = email
        msg['Subject'] = f"🎉 Happy Birthday {name}! 🎂"
        
        # Create HTML email body
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: 'Arial', sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    margin: 0;
                    padding: 40px 20px;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 20px;
                    padding: 40px;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                    text-align: center;
                }}
                .header {{
                    color: #ff6b6b;
                    font-size: 36px;
                    margin-bottom: 20px;
                }}
                .message {{
                    font-size: 18px;
                    color: #333;
                    line-height: 1.6;
                    margin: 20px 0;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 2px solid #f0f0f0;
                    color: #666;
                    font-size: 14px;
                }}
                .emoji {{
                    font-size: 48px;
                    margin: 20px 0;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="emoji">🎂🎉🎁</div>
                <h1 class="header">Happy Birthday {name}!</h1>
                <div class="message">
                    {message}
                </div>
                <div class="footer">
                    <p>This birthday wish was sent automatically with ❤️</p>
                    <p>Have a wonderful celebration! 🎊</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html_body, 'html'))
        
        # Connect to SMTP server and send email
        print(f"📧 Sending email to {name} ({email})...")
        
        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            server.starttls()  # Secure the connection
            server.login(config.EMAIL_ADDRESS, config.EMAIL_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ Email successfully sent to {name}")
        return True
        
    except smtplib.SMTPAuthenticationError:
        print("❌ SMTP Authentication failed. Check your email and app password in config.py")
        return False
    except smtplib.SMTPException as e:
        print(f"❌ SMTP error occurred: {e}")
        return False
    except Exception as e:
        print(f"❌ Error sending email to {name}: {e}")
        return False

def send_birthday_wishes(contact):
    """Send birthday wishes via email"""
    name = contact['name']
    email = contact.get('email')
    
    print(f"\n🎊 Processing birthday wish for {name}...")
    
    # Customize message with name
    personalized_message = f"Dear {name},\n\n{config.BIRTHDAY_MESSAGE}\n\nWishing you all the best on your special day!"
    
    # Send email
    if email:
        email_success = send_email(email, name, personalized_message)
        return email_success
    else:
        print(f"❌ No email address for {name}, skipping...")
        return False

def main():
    """Main function to run the birthday wishing application"""
    print("=" * 50)
    print("🎉 AUTO BIRTHDAY WISHING APPLICATION 🎉")
    print("=" * 50)
    
    # Check email configuration
    if not config.EMAIL_ENABLED:
        print("❌ Email is disabled in config.py. Please set EMAIL_ENABLED = True")
        return
        
    if config.EMAIL_ADDRESS == "your_email@gmail.com":
        print("❌ Please update your email address in config.py")
        return
        
    if config.EMAIL_PASSWORD == "your_app_password":
        print("❌ Please update your app password in config.py")
        return
    
    print("📖 Reading contacts...")
    contacts_df = read_contacts()
    
    if contacts_df.empty:
        print("❌ No contacts found or error reading file")
        return
    
    print(f"✅ Found {len(contacts_df)} contacts in total")
    
    birthdays_today = check_birthdays(contacts_df)
    
    if not birthdays_today:
        print("🎊 No birthdays today! Check back tomorrow!")
        return
    
    print(f"\n🎂 Found {len(birthdays_today)} birthdays today!")
    print("Starting to send birthday wishes...")
    
    successful_wishes = 0
    failed_wishes = 0
    
    for contact in birthdays_today:
        if send_birthday_wishes(contact):
            successful_wishes += 1
        else:
            failed_wishes += 1
        
        # Wait between sends to avoid rate limiting
        time.sleep(3)
    
    print("\n" + "=" * 50)
    print("📊 BIRTHDAY WISHING SUMMARY:")
    print(f"✅ Successful: {successful_wishes}")
    print(f"❌ Failed: {failed_wishes}")
    print(f"📧 Total processed: {len(birthdays_today)}")
    print("=" * 50)

if __name__ == "__main__":
    main()