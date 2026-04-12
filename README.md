
# Auto Email Certificates

Automate the creation of personalized certificates and send them as HTML emails with attachments. Ideal for events, workshops, and academic use. Supports batch processing, error logging, Arabic/RTL text, and bilingual certificate generation.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Auto--Email--Certificates-blue?logo=github)](https://github.com/Hussain560/Auto-Email-Certificates)

Automated certificate generation and email distribution system. Generate personalized PNG certificates and send them via formatted HTML emails with inline images and attachments.

## ✨ Features

- 🎓 **Certificate Generation** - Create personalized PNG certificates in English or Arabic
- 📧 **Automated Email Distribution** - Send Arabic HTML emails with inline images and attachments
- 🌍 **RTL & Arabic Support** - Full support for right-to-left rendering in certificates
- 📊 **CSV-Based Input** - Easy recipient management with CSV files
- 🔄 **Error Handling** - Automatic logging of failed sends for retry
- 🖥️ **Cross-Platform** - Works on Windows, macOS, and Linux
- 📝 **Interactive CLI** - User-friendly command-line interface

## 📋 Prerequisites

- Python 3.8 or higher
- SMTP server credentials (Gmail, Outlook, etc.)

## 🚀 Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Hussain560/Auto-Email-Certificates.git
   cd Auto-Email-Certificates
   ```

2. **Create a virtual environment and activate it:**
   ```bash
   python -m venv .venv

   # On Windows
   .venv\Scripts\activate

   # On macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## ⚙️ Configuration

1. **Create a `.env` file in the project root:**
   ```bash
   # Copy the example file
   cp .env.example .env
   ```

2. **Configure your SMTP credentials in `.env`:**
   ```env
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   EMAIL_USER=your-email@example.com
   EMAIL_PASSWORD=your-app-password
   ```

   > **Note:** For Gmail, you need to use an [App Password](https://support.google.com/accounts/answer/185833). Regular passwords won't work with 2FA enabled.

## 📁 Project Structure

```
Auto-Email-Certificates/
├── src/
│   ├── main.py                 # CLI entry point
│   ├── certificate_generator.py # Certificate creation logic
│   ├── email_sender.py         # SMTP and email handling
│   ├── csv_handler.py          # CSV processing and validation
│   ├── template_handler.py     # Template management
│   └── config.py               # Configuration and environment variables
├── data/
│   ├── recipients.csv          # Input: recipient list (name, email)
│   └── not_sent_emails.csv     # Output: failed email log
├── templates/
│   ├── email_template.html     # HTML email template
│   ├── certificate_template.png # Certificate background
│   ├── font.ttf                # Custom font for certificates
│   ├── header.png              # Email header image
│   └── icons/                  # Email icons
├── Certificates/               # Generated certificates output
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
└── README.md
```

## 📝 Preparing Your Data

### CSV Extraction Utility

If you are starting from a survey export, use [data/extract_data.py](data/extract_data.py) to generate [data/recipients.csv](data/recipients.csv).

- Supports semicolon-separated exports from Google Forms / Excel
- Cleans hidden characters and extra spaces from names and emails
- Normalizes English names into capitalized form for certificate output
- Removes duplicate email addresses automatically

### Recipients CSV

Create a `recipients.csv` file in the `data/` folder with the following format:

```csv
name,email
John Doe,john@example.com
Jane Smith,jane@example.com
Ahmed Ali,ahmed@example.com
```

### Required Templates

Place the following files in the `templates/` folder:
- `certificate_template.png` - Background image for certificates
- `font.ttf` - Font file for text rendering (supports Arabic/RTL and English)
- `email_template.html` - HTML template for emails
- `header.png` - Email header image
- `icons/` - Folder containing email icons

## 🎯 Usage

Run the application:

```bash
python src/main.py
```

### Interactive Menu

```
========================================
Certificate Management System
Current Language: English
========================================

0. Change Language
1. Generate Certificates
2. Send Emails
3. Exit
```

### Available Options

1. **Generate Certificates**
   - Uses the selected language for certificate generation
   - Reads `data/recipients.csv`
   - Creates personalized PNG certificates
   - Saves to `Certificates/` folder

2. **Send Emails**
   - Sends Arabic HTML emails with embedded images
   - Attaches generated certificates
   - Logs failures to `data/not_sent_emails.csv`

3. **Exit**
   - Closes the application

### Recipient Name Formatting

The extraction script keeps full names and normalizes English names to title case so certificates look cleaner. For example, `nooraleeman adel al-shawesh` becomes `Nooraleeman Adel Al-Shawesh`.

### Example Session

```
Please select a language (1-2): 1

========================================
Certificate Management System
Current Language: English
========================================

0. Change Language / تغيير اللغة
1. Generate Certificates
2. Send Emails
3. Exit
```

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| **SMTP Authentication Error** | Enable App Passwords for Gmail/Outlook, verify credentials in `.env` |
| **Missing Templates** | Ensure all required files exist in `templates/` folder |
| **Font Rendering Issues** | Verify `font.ttf` supports your character set, especially for Arabic/RTL and English certificate names |
| **CSV Parsing Errors** | Check CSV format: semicolon exports are supported, and the extractor writes `data/recipients.csv` |
| **Email Not Sending** | Check SMTP server, port (587), and TLS settings |

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Hussain Albayabi | KFU CCSIT Cybersecurity Club**

## 🙏 Acknowledgments

- Built with Python, Pillow, and Jinja2
- Supports Arabic text rendering with arabic-reshaper and python-bidi

---

**⚠️ Security Note:** Never commit your `.env` file to version control. It contains sensitive credentials and is already included in `.gitignore`.
