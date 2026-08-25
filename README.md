# CloudVault

CloudVault is a secure cloud file-storage web application built with Python Flask and Amazon Web Services (AWS).

Users can sign up, log in, upload files, view their files, download files using temporary secure URLs, and monitor storage usage.

## Features

- User signup and login
- Amazon Cognito authentication
- JWT access-token verification
- Secure file upload
- Private Amazon S3 file storage
- User-specific file organization
- DynamoDB file metadata
- File listing
- Secure temporary download URLs
- Storage usage calculation
- Flask REST API
- HTML/CSS/JavaScript frontend

## AWS Services

### Amazon Cognito

Handles user signup, login, confirmation, and authentication tokens.

The frontend sends the access token to the Flask backend:

```text
Authorization: Bearer <access-token>
user_id/filename
Table: cloudvault_files
Partition Key: user_id
Sort Key: file_id
Application Port: 80
User
 |
 v
Frontend
 |
 v
Amazon Cognito
 |
 | Access Token
 v
Flask Backend - EC2
 |
 +------> Amazon S3
 |         File Storage
 |
 +------> DynamoDB
           File Metadata
cloudvault/
├── app.py
├── requirements.txt
├── .gitignore
├── README.md
└── frontend/
    ├── index.html
    └── dashboard.html
POST /upload
GET  /files
GET  /download/<file_id>
GET  /storage-info
Authorization: Bearer <access-token>
sudo yum update -y
sudo yum install -y python3 python3-pip
git clone https://github.com/PranavChavan30/cloudvault.git
cd cloudvault
pip3 install -r requirements.txt
python3 app.py
cd frontend
python3 -m http.server 8080 --bind 0.0.0.0
Flask
flask-cors
boto3
python-jose
requests
gunicorn
pip3 install -r requirements.txt
## Author

**Pranav Chavan**

GitHub: https://github.com/PranavChavan30/cloudvault
