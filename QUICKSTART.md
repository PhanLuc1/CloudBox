# Quick Start Guide

## Local Development Setup (5 minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Create .env file
```bash
cp .env.example .env
```

Edit `.env` and set:
```
DATABASE_URL=sqlite:///./cloudbox.db  # For quick start with SQLite
SECRET_KEY=your-secret-key-here
```

### 3. Run the application
```bash
# Method 1: Direct run
uvicorn app.main:app --reload

# Method 2: Python script
python -m app.main
```

API will be available at: http://localhost:8000
API docs: http://localhost:8000/docs

## With Docker (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Test the API

### 1. Register a user
```bash
curl -X POST http://localhost:8000/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test User",
    "email": "test@example.com",
    "password": "password123"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:8000/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

Save the token from response!

### 3. Upload a file
```bash
curl -X POST http://localhost:8000/v1/files/upload \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -F "file=@/path/to/your/file.jpg"
```

### 4. Get your files
```bash
curl http://localhost:8000/v1/files \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## API Documentation

Visit http://localhost:8000/docs for interactive API documentation (Swagger UI)

## Production Deployment

### Option 1: AWS Elastic Beanstalk (Easiest)
See `DEPLOYMENT_EB.md` for step-by-step guide

### Option 2: AWS EC2 (More control)
See `DEPLOYMENT_EC2.md` for complete setup

### Option 3: Docker on any cloud
```bash
docker build -t cloudbox-api .
docker run -d -p 8000:8000 --env-file .env cloudbox-api
```

## Environment Variables

**Required:**
- `DATABASE_URL` - Database connection string
- `SECRET_KEY` - JWT secret key

**Optional (for AWS S3):**
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `S3_BUCKET_NAME`
- `AWS_REGION`

If AWS S3 is not configured, files will be stored locally in `./uploads` directory.

## Common Issues

### Database connection error
- Make sure PostgreSQL is running
- Check DATABASE_URL is correct
- For SQLite: use `sqlite:///./cloudbox.db`

### Import errors
- Make sure you're in the project root directory
- Virtual environment activated
- All dependencies installed

### File upload fails
- Check storage limits in config
- Verify AWS S3 credentials if using S3
- Check file size limits

## Next Steps

1. Configure AWS S3 for production file storage
2. Setup PostgreSQL database for production
3. Configure CORS for your frontend URL
4. Setup monitoring and logging
5. Enable HTTPS with SSL certificate

## Support

- API Documentation: http://localhost:8000/docs
- Issues: Create an issue on GitHub
- Email: support@cloudbox.com
