# CloudVault

CloudVault is a secure cloud file-storage web application built with Python Flask and Amazon Web Services (AWS).

Users can sign up, log in, upload files, view their files, download files using temporary secure URLs, and monitor storage usage.

## AWS Architecture

CloudVault is built around multiple AWS services:

- Amazon EC2 - Runs the Flask backend
- Amazon S3 - Stores uploaded files securely
- Amazon DynamoDB - Stores file metadata
- Amazon Cognito - Handles user authentication
- AWS IAM Role - Provides secure AWS permissions to EC2

## AWS Services

### 1. Amazon EC2

EC2 hosts and runs the Flask backend application.

The Flask API handles file uploads, file listing, downloads, and storage information.

Application port:

80

### 2. Amazon S3

S3 stores the actual uploaded files.

Files are organized using the authenticated user's ID:

user_id/filename

The S3 bucket remains private.

For downloads, the Flask backend generates temporary S3 presigned URLs instead of exposing the bucket publicly.

### 3. Amazon Cognito

Cognito provides user authentication.

It handles:

- User signup
- User login
- User confirmation
- Access tokens

The frontend sends the Cognito access token to the Flask backend:

Authorization: Bearer <access-token>

The backend verifies the token before allowing users to access their files.

### 4. Amazon DynamoDB

DynamoDB stores metadata about uploaded files.

Table:

cloudvault_files

Keys:

Partition Key: user_id
Sort Key: file_id

File metadata includes:

- filename
- file_size
- s3_key
- uploaded_at

The actual file is stored in S3. DynamoDB stores information about the file.

### 5. AWS IAM Role

The EC2 instance uses an IAM role to securely access AWS services.

The role provides permissions for:

- Amazon S3
- Amazon DynamoDB

AWS access keys are not stored inside the application.

## Architecture Flow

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

## Backend API

POST /upload
Uploads a file to S3 and stores its metadata in DynamoDB.

GET /files
Returns files belonging to the authenticated user.

GET /download/<file_id>
Generates a temporary presigned URL for downloading a file.

GET /storage-info
Returns the user's storage usage in bytes, MB and GB.

## Project Structure

cloudvault/
├── app.py
├── requirements.txt
├── .gitignore
├── README.md
└── frontend/
    ├── index.html
    └── dashboard.html

## Requirements

- Python 3
- Flask
- flask-cors
- boto3
- python-jose
- requests
- gunicorn
- AWS Account

## Installation

Install Python and pip:

sudo yum update -y
sudo yum install -y python3 python3-pip

Clone the project:

git clone https://github.com/PranavChavan30/cloudvault.git
cd cloudvault

Install dependencies:

pip3 install -r requirements.txt

Run the Flask backend:

python3 app.py

Run the frontend:

cd frontend
python3 -m http.server 8080 --bind 0.0.0.0

## AWS Configuration

AWS Region:

us-east-1

Cognito User Pool:

us-east-1_gqpbxWg4n

S3 Bucket:

mycloudvault-bucket

DynamoDB Table:

cloudvault_files

The application uses the EC2 IAM role for AWS authentication.

## Security

- S3 bucket is private
- Files are separated by user ID
- Cognito access tokens are verified by the backend
- Downloads use temporary presigned URLs
- AWS access keys are not stored in the application
- DynamoDB stores metadata instead of actual files
- IAM permissions control AWS resource access

## Author

Pranav Chavan

GitHub:
https://github.com/PranavChavan30/cloudvault
