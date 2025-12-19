# AWS EC2 Deployment Guide

## Prerequisites

- AWS Account
- SSH key pair
- Domain name (optional)

## Step 1: Launch EC2 Instance

1. Go to AWS EC2 Console
2. Click "Launch Instance"
3. Choose **Ubuntu Server 22.04 LTS**
4. Instance type: **t2.small** or **t2.micro** (free tier)
5. Create/select key pair
6. Security Group:
   - SSH (22) - Your IP
   - HTTP (80) - 0.0.0.0/0
   - HTTPS (443) - 0.0.0.0/0
   - Custom TCP (8000) - 0.0.0.0/0
7. Launch instance

## Step 2: Connect to EC2

```bash
# SSH into instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# Update system
sudo apt update && sudo apt upgrade -y
```

## Step 3: Install Dependencies

```bash
# Install Python and pip
sudo apt install python3.11 python3-pip python3-venv -y

# Install PostgreSQL
sudo apt install postgresql postgresql-contrib -y

# Install Nginx
sudo apt install nginx -y

# Install Git
sudo apt install git -y
```

## Step 4: Setup PostgreSQL

```bash
# Switch to postgres user
sudo -u postgres psql

# In PostgreSQL:
CREATE DATABASE cloudbox;
CREATE USER cloudbox_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE cloudbox TO cloudbox_user;
\q
```

## Step 5: Clone and Setup Application

```bash
# Create app directory
sudo mkdir -p /var/www/cloudbox
sudo chown ubuntu:ubuntu /var/www/cloudbox

# Clone repository (or upload files)
cd /var/www/cloudbox
git clone https://github.com/yourusername/cloudbox-backend.git .

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
nano .env
```

.env content:
```bash
DATABASE_URL=postgresql://cloudbox_user:your_secure_password@localhost:5432/cloudbox
SECRET_KEY=your-super-secret-key-change-this
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
S3_BUCKET_NAME=your-s3-bucket
AWS_REGION=us-east-1
FRONTEND_URL=https://your-frontend-domain.com
ENVIRONMENT=production
```

## Step 6: Setup Gunicorn

```bash
# Install gunicorn
pip install gunicorn

# Test run
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

Create systemd service:
```bash
sudo nano /etc/systemd/system/cloudbox.service
```

Content:
```ini
[Unit]
Description=CloudBox API
After=network.target

[Service]
User=ubuntu
Group=ubuntu
WorkingDirectory=/var/www/cloudbox
Environment="PATH=/var/www/cloudbox/venv/bin"
ExecStart=/var/www/cloudbox/venv/bin/gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

[Install]
WantedBy=multi-user.target
```

Enable and start service:
```bash
sudo systemctl daemon-reload
sudo systemctl start cloudbox
sudo systemctl enable cloudbox
sudo systemctl status cloudbox
```

## Step 7: Setup Nginx as Reverse Proxy

```bash
sudo nano /etc/nginx/sites-available/cloudbox
```

Content:
```nginx
server {
    listen 80;
    server_name your-domain.com;  # or EC2 public IP

    client_max_body_size 100M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/cloudbox /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Step 8: Setup SSL with Let's Encrypt (Optional)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Get SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal is set up automatically
```

## Step 9: Setup S3 Bucket

See main README.md or use AWS Console to:
1. Create S3 bucket
2. Configure CORS
3. Set bucket policy for public read
4. Get access keys

## Monitoring and Logs

```bash
# View application logs
sudo journalctl -u cloudbox -f

# View Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Restart service
sudo systemctl restart cloudbox

# Check service status
sudo systemctl status cloudbox
```

## Updating the Application

```bash
cd /var/www/cloudbox
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart cloudbox
```

## Firewall Setup (Optional but Recommended)

```bash
# Enable UFW
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable
sudo ufw status
```

## Backup Database

```bash
# Create backup script
nano ~/backup.sh
```

Content:
```bash
#!/bin/bash
BACKUP_DIR="/home/ubuntu/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
mkdir -p $BACKUP_DIR

pg_dump -U cloudbox_user cloudbox > $BACKUP_DIR/cloudbox_$TIMESTAMP.sql
```

```bash
chmod +x ~/backup.sh

# Add to crontab (daily at 2 AM)
crontab -e
# Add: 0 2 * * * /home/ubuntu/backup.sh
```

## Performance Tuning

1. **PostgreSQL**: Edit `/etc/postgresql/14/main/postgresql.conf`
   - shared_buffers = 256MB
   - effective_cache_size = 1GB
   - maintenance_work_mem = 64MB

2. **Gunicorn Workers**: Adjust based on CPU cores
   ```
   workers = (2 * CPU_cores) + 1
   ```

3. **Nginx**: Enable gzip compression in `/etc/nginx/nginx.conf`

## Troubleshooting

```bash
# Check if service is running
sudo systemctl status cloudbox

# Check port binding
sudo netstat -tlnp | grep 8000

# Check database connection
sudo -u postgres psql -d cloudbox

# Test Nginx configs
sudo nginx -t

# View error logs
sudo journalctl -u cloudbox -n 100
```

## Security Recommendations

1. Keep system updated: `sudo apt update && sudo apt upgrade`
2. Use strong passwords for database
3. Restrict SSH access to specific IPs
4. Enable firewall (UFW)
5. Regular backups
6. Monitor logs regularly
7. Keep dependencies updated
8. Use environment variables for secrets
9. Enable HTTPS with SSL certificates
10. Configure proper CORS settings
