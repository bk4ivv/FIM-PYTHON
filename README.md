# FIM - Foreigner in Malaysia (Python Web Version)

A language-first, worker-focused web application providing easy access to official Malaysian services for foreign workers.

## Overview

FIM is now a modern Python Flask web application that helps foreign workers in Malaysia easily access:

- **Visa Status**: Check immigration and visa application status
- **FOMEMA Medical Checks**: Track medical screening status  
- **Community Portal**: Connect with other workers
- **Multilingual Support**: 20+ languages including Bengali, Malay, Tamil, Urdu, Hindi, and more

## Features

✨ **Multilingual Interface** - Support for 20+ languages

🌐 **Web-Based** - Access from any device with a browser

🔐 **Secure Authentication** - Supabase authentication system

📱 **Responsive Design** - Works on desktop, tablet, and mobile

🔍 **QR Code Scanning** - Scan documents and verify information

👥 **Community Features** - Connect with other foreign workers

⚡ **Fast & Reliable** - Optimized performance and uptime

## Tech Stack

- **Backend**: Python 3.11+
- **Framework**: Flask
- **Database**: Supabase (PostgreSQL)
- **Authentication**: Supabase Auth
- **Image Processing**: OpenCV, Pillow
- **QR Code**: pyzbar
- **Frontend**: HTML5, CSS3, JavaScript
- **Deployment**: Docker, Docker Compose

## Installation

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Docker and Docker Compose (optional)

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/bk4ivv/FIM-JAVA.git
   cd FIM-JAVA
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\\Scripts\\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your Supabase credentials
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

   The application will be available at `http://localhost:5000`

## Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

2. **Access the application**
   ```
   http://localhost:5000
   ```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your_secret_key_here

SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key
SUPABASE_SERVICE_KEY=your_service_role_key

EMAIL_REDIRECT_URL=http://localhost:5000/login
PORT=5000
```

## Credits

Created by **Khandaker Md Borhan Kabir** (@bk4ivv)
A Malaysia-based foreign worker and Metal CNC Operator

---

**Made for workers, with care** 💙
