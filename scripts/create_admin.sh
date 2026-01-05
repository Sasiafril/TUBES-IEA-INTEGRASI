#!/bin/bash
# Script untuk membuat akun admin
# Usage: ./scripts/create_admin.sh

echo "Creating admin account..."

# Copy script ke container dan jalankan
docker cp scripts/create_admin.py member_service:/tmp/create_admin.py
docker exec member_service python /tmp/create_admin.py

if [ $? -eq 0 ]; then
    echo "✓ Admin account created successfully!"
    echo "  - Member ID: admin"
    echo "  - Password: admin123"
else
    echo "✗ Failed to create admin account"
    exit 1
fi

