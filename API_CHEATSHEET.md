# CloudBox API Endpoints Cheat Sheet

Base URL: `http://localhost:8000/v1` (local) or `https://your-domain.com/v1` (production)

## Authentication

### Register
```bash
POST /auth/register
Body: { "name": "string", "email": "string", "password": "string" }
Returns: { "user": {...}, "token": "string" }
```

### Login
```bash
POST /auth/login
Body: { "email": "string", "password": "string" }
Returns: { "user": {...}, "token": "string" }
```

### Logout
```bash
POST /auth/logout
Headers: Authorization: Bearer {token}
Returns: { "message": "Logged out successfully" }
```

### Get Current User
```bash
GET /auth/me
Headers: Authorization: Bearer {token}
Returns: { "id": "string", "name": "string", ... }
```

## Files

### Upload File
```bash
POST /files/upload
Headers: Authorization: Bearer {token}
Body: multipart/form-data
  - file: File
  - folderId: string (optional)
Returns: File object
```

### Get User Files
```bash
GET /files?folderId={id}&type={type}&search={query}&page={n}&limit={n}
Headers: Authorization: Bearer {token}
Returns: { "files": [...], "pagination": {...} }
```

### Get File by ID
```bash
GET /files/{fileId}
Headers: Authorization: Bearer {token}
Returns: File object with owner and shared_with info
```

### Update File
```bash
PATCH /files/{fileId}
Headers: Authorization: Bearer {token}
Body: { "name": "string", "isPublic": boolean, "folderId": "string" }
Returns: Updated file object
```

### Delete File
```bash
DELETE /files/{fileId}
Headers: Authorization: Bearer {token}
Returns: { "message": "File deleted successfully" }
```

### Download File
```bash
GET /files/{fileId}/download
Headers: Authorization: Bearer {token}
Returns: File binary data
```

### Get Shared Files
```bash
GET /files/shared?page={n}&limit={n}
Headers: Authorization: Bearer {token}
Returns: { "files": [...], "pagination": {...} }
```

### Get Favorite Files
```bash
GET /files/favorites?page={n}&limit={n}
Headers: Authorization: Bearer {token}
Returns: { "files": [...], "pagination": {...} }
```

## File Sharing

### Share File
```bash
POST /files/{fileId}/share
Headers: Authorization: Bearer {token}
Body: { "userIds": ["string", "string", ...] }
Returns: { "message": "...", "sharedWith": [...] }
```

### Revoke Share
```bash
DELETE /files/{fileId}/share/{userId}
Headers: Authorization: Bearer {token}
Returns: { "message": "Share access revoked successfully" }
```

## Likes & Favorites

### Like File
```bash
POST /files/{fileId}/like
Headers: Authorization: Bearer {token}
Returns: { "fileId": "string", "likes": number, "isLiked": true }
```

### Unlike File
```bash
DELETE /files/{fileId}/like
Headers: Authorization: Bearer {token}
Returns: { "fileId": "string", "likes": number, "isLiked": false }
```

### Add to Favorites
```bash
POST /files/{fileId}/favorite
Headers: Authorization: Bearer {token}
Returns: { "fileId": "string", "isFavorite": true }
```

### Remove from Favorites
```bash
DELETE /files/{fileId}/favorite
Headers: Authorization: Bearer {token}
Returns: { "fileId": "string", "isFavorite": false }
```

## Folders

### Create Folder
```bash
POST /folders
Headers: Authorization: Bearer {token}
Body: { "name": "string", "parentId": "string" (optional) }
Returns: Folder object
```

### Get Folders
```bash
GET /folders?parentId={id}
Headers: Authorization: Bearer {token}
Returns: { "folders": [...] }
```

### Delete Folder
```bash
DELETE /folders/{folderId}
Headers: Authorization: Bearer {token}
Returns: { "message": "Folder deleted successfully" }
```

## Friends

### Search Users
```bash
GET /users/search?q={query}
Headers: Authorization: Bearer {token}
Returns: Array of user objects with friendship status
```

### Send Friend Request
```bash
POST /friends/request
Headers: Authorization: Bearer {token}
Body: { "friendId": "string" }
Returns: Friend request object
```

### Get Friends List
```bash
GET /friends?status={pending|accepted}
Headers: Authorization: Bearer {token}
Returns: { "friends": [...] }
```

### Accept Friend Request
```bash
POST /friends/{requestId}/accept
Headers: Authorization: Bearer {token}
Returns: Updated friend request object
```

### Reject Friend Request
```bash
POST /friends/{requestId}/reject
Headers: Authorization: Bearer {token}
Returns: Updated friend request object
```

### Remove Friend
```bash
DELETE /friends/{friendId}
Headers: Authorization: Bearer {token}
Returns: { "message": "Friend removed successfully" }
```

## Storage

### Get Storage Stats
```bash
GET /storage/stats
Headers: Authorization: Bearer {token}
Returns: {
  "storageUsed": number,
  "storageLimit": number,
  "storagePercent": number,
  "fileCount": number,
  "filesByType": {...}
}
```

## Error Responses

All endpoints may return:
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 409: Conflict
- 413: Payload Too Large
- 500: Internal Server Error

## Example Usage with curl

```bash
# 1. Register
TOKEN=$(curl -X POST http://localhost:8000/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","email":"john@example.com","password":"password123"}' \
  | jq -r '.token')

# 2. Upload file
curl -X POST http://localhost:8000/v1/files/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@photo.jpg"

# 3. Get files
curl http://localhost:8000/v1/files \
  -H "Authorization: Bearer $TOKEN"

# 4. Search users
curl "http://localhost:8000/v1/users/search?q=jane" \
  -H "Authorization: Bearer $TOKEN"

# 5. Send friend request
curl -X POST http://localhost:8000/v1/friends/request \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"friendId":"user-id-here"}'
```

## Example Usage with JavaScript (Fetch)

```javascript
// Login
const response = await fetch('http://localhost:8000/v1/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'john@example.com',
    password: 'password123'
  })
});
const { token } = await response.json();

// Upload file
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const uploadResponse = await fetch('http://localhost:8000/v1/files/upload', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${token}` },
  body: formData
});
const file = await uploadResponse.json();

// Get files
const filesResponse = await fetch('http://localhost:8000/v1/files', {
  headers: { 'Authorization': `Bearer ${token}` }
});
const { files } = await filesResponse.json();
```
