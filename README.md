# CloudBox Backend API

FastAPI backend cho CloudBox - Cloud Storage with Social Features

## Tech Stack

- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM
- **PostgreSQL** - Database
- **JWT** - Authentication
- **AWS S3** - File storage
- **Pillow** - Image processing (thumbnails)

## Project Structure

```
cloudbox-backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── database.py          # Database connection
│   ├── dependencies.py      # Common dependencies
│   ├── models/              # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── file.py
│   │   ├── folder.py
│   │   ├── friend.py
│   │   └── file_share.py
│   ├── schemas/             # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── file.py
│   │   ├── folder.py
│   │   └── friend.py
│   ├── routers/             # API routes
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── files.py
│   │   ├── folders.py
│   │   ├── friends.py
│   │   └── storage.py
│   ├── services/            # Business logic
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── file_service.py
│   │   ├── s3_service.py
│   │   └── thumbnail.py
│   └── utils/               # Utilities
│       ├── __init__.py
│       ├── security.py
│       └── helpers.py
├── requirements.txt
├── .env.example
└── README.md
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

### 3. Database Setup

```bash
# Create PostgreSQL database
createdb cloudbox

# Run migrations (auto-created on startup)
python -m app.main
```

### 4. Run Development Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at: `http://localhost:8000`
API docs: `http://localhost:8000/docs`

## Deployment to AWS

### Option 1: AWS Elastic Beanstalk

```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init -p python-3.11 cloudbox-api

# Create environment
eb create cloudbox-prod

# Deploy
eb deploy
```

### Option 2: AWS EC2 + Docker

```bash
# Build Docker image
docker build -t cloudbox-api .

# Push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR_ECR_URL
docker tag cloudbox-api:latest YOUR_ECR_URL/cloudbox-api:latest
docker push YOUR_ECR_URL/cloudbox-api:latest
```

### Option 3: AWS Lambda (Serverless)

```bash
# Install Mangum
pip install mangum

# Deploy with AWS SAM or Serverless Framework
```

## Environment Variables

```
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/cloudbox

# JWT
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AWS S3
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_REGION=us-east-1
S3_BUCKET_NAME=cloudbox-files

# Storage
MAX_FILE_SIZE_MB=100
STORAGE_LIMIT_GB=10

# CORS
FRONTEND_URL=http://localhost:3000
```

## API Documentation

API documentation is automatically generated and available at `/docs` (Swagger UI) and `/redoc` (ReDoc).

## Testing

```bash
pytest tests/
```
