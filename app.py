from flask import Flask, request, jsonify
from flask_cors import CORS
import boto3
import uuid
import os
import requests
from jose import jwt
from functools import lru_cache
from boto3.dynamodb.conditions import Key
from datetime import datetime, timezone

app = Flask(__name__)
CORS(app)

# =========================
# AWS CONFIGURATION
# =========================

AWS_REGION = "us-east-1"

S3_BUCKET = "mycloudvault-bucket"
DYNAMODB_TABLE = "cloudvault_files"
COGNITO_USER_POOL_ID = "us-east-1_gqpbxWg4n"

COGNITO_ISSUER = (
    f"https://cognito-idp.{AWS_REGION}.amazonaws.com/"
    f"{COGNITO_USER_POOL_ID}"
)

JWKS_URL = f"{COGNITO_ISSUER}/.well-known/jwks.json"

s3 = boto3.client(
    "s3",
    region_name=AWS_REGION
)

dynamodb = boto3.resource(
    "dynamodb",
    region_name=AWS_REGION
)

table = dynamodb.Table(DYNAMODB_TABLE)


# =========================
# COGNITO JWT VERIFICATION
# =========================

@lru_cache(maxsize=1)
def get_cognito_keys():
    response = requests.get(JWKS_URL, timeout=5)
    response.raise_for_status()
    return response.json()["keys"]


def verify_token():

    auth_header = request.headers.get("Authorization")

    if not auth_header:
        return None, "Authorization header missing"

    if not auth_header.startswith("Bearer "):
        return None, "Invalid Authorization header"

    token = auth_header.split(" ", 1)[1]

    try:
        # Get Cognito public keys
        keys = get_cognito_keys()

        # Read token header
        header = jwt.get_unverified_header(token)

        # Find matching public key
        key = next(
            (k for k in keys if k["kid"] == header["kid"]),
            None
        )

        if not key:
            return None, "Public key not found"

        # Verify JWT
        claims = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            issuer=COGNITO_ISSUER,
            options={
                "verify_aud": False
            }
        )

        # Access token must have token_use = access
        if claims.get("token_use") != "access":
            return None, "Invalid token type"

        # Cognito access token contains username
        user_id = claims.get("sub")

        if not user_id:
            return None, "User ID not found in token"

        return user_id, None

    except Exception as e:
        return None, f"Token verification failed: {str(e)}"


# =========================
# POST /upload
# =========================

@app.route("/upload", methods=["POST"])
def upload_file():

    user_id, error = verify_token()

    if error:
        return jsonify({
            "error": error
        }), 401

    if "file" not in request.files:
        return jsonify({
            "error": "No file provided"
        }), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({
            "error": "Filename is empty"
        }), 400

    filename = os.path.basename(file.filename)

    # Generate unique file ID
    file_id = str(uuid.uuid4())

    # Required S3 key format
    s3_key = f"{user_id}/{filename}"

    # Get file size
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    try:

        # Upload file to S3
        s3.upload_fileobj(
            file,
            S3_BUCKET,
            s3_key
        )

        # Save metadata in DynamoDB
        table.put_item(
            Item={
                "user_id": user_id,
                "file_id": file_id,
                "filename": filename,
                "file_size": file_size,
                "s3_key": s3_key,
                "uploaded_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }
        )

        return jsonify({
            "message": "File uploaded successfully",
            "file_id": file_id,
            "filename": filename,
            "file_size": file_size,
            "s3_key": s3_key
        }), 201

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500


# =========================
# GET /files
# =========================

@app.route("/files", methods=["GET"])
def get_files():

    user_id, error = verify_token()

    if error:
        return jsonify({
            "error": error
        }), 401

    try:

        response = table.query(
            KeyConditionExpression=
            Key("user_id").eq(user_id)
        )

        files = response.get("Items", [])

        return jsonify({
            "user_id": user_id,
            "files": files
        }), 200

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500


# =========================
# GET /download/<file_id>
# =========================

@app.route("/download/<file_id>", methods=["GET"])
def download_file(file_id):

    user_id, error = verify_token()

    if error:
        return jsonify({
            "error": error
        }), 401

    try:

        # Because user_id is part of the key,
        # the file automatically belongs to this user.
        response = table.get_item(
            Key={
                "user_id": user_id,
                "file_id": file_id
            }
        )

        item = response.get("Item")

        if not item:
            return jsonify({
                "error": "File not found"
            }), 404

        s3_key = item["s3_key"]

        # Generate temporary download URL
        download_url = s3.generate_presigned_url(
            "get_object",
            Params={
                "Bucket": S3_BUCKET,
                "Key": s3_key
            },
            ExpiresIn=3600
        )

        return jsonify({
            "file_id": file_id,
            "filename": item["filename"],
            "download_url": download_url,
            "expires_in": 3600
        }), 200

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500


# =========================
# GET /storage-info
# =========================

@app.route("/storage-info", methods=["GET"])
def storage_info():

    user_id, error = verify_token()

    if error:
        return jsonify({
            "error": error
        }), 401

    try:

        response = table.query(
            KeyConditionExpression=
            Key("user_id").eq(user_id)
        )

        total_size = 0

        for item in response.get("Items", []):
            total_size += int(
                item.get("file_size", 0)
            )

        total_mb = total_size / (1024 * 1024)

        total_gb = total_size / (
            1024 * 1024 * 1024
        )

        return jsonify({
            "user_id": user_id,
            "total_bytes": total_size,
            "total_mb": round(total_mb, 2),
            "total_gb": round(total_gb, 4)
        }), 200

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500


# =========================
# START FLASK SERVER
# =========================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=80,
        debug=False
    )
