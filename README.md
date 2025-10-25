# GPU Backend for AI Music Studio

FastAPI service that generates AI music with vocals using MusicGen + Bark.

## Quick Deploy to RunPod Serverless

### Prerequisites
- RunPod account with 24GB serverless tier selected
- Git repository containing this code (or zip file)

### Deployment Steps

1. **Go to RunPod Serverless**
   - Navigate to https://www.runpod.io/console/serverless
   - Click "New Endpoint"

2. **Configure Endpoint**
   - Name: `ai-music-generator`
   - Select GPU: **24GB tier** (RTX 4090, L4, A5000, 3090)
   - Container Image: `pytorch/pytorch:2.1.0-cuda11.8-cudnn8-runtime`
   - Docker Command: Leave empty (uses CMD from Dockerfile)

3. **Add Your Code**
   - **Option A - GitHub**: Connect your repo
   - **Option B - Upload**: Zip this folder and upload
   - **Option C - Docker Hub**: Build and push custom image

4. **Environment Variables** (Optional)
   ```
   LOG_LEVEL=INFO
   ```

5. **Configure Resources**
   - Workers: 0-2 (auto-scale)
   - GPU Count: 1
   - Container Disk: 30GB
   - Volume: Optional (for model caching)

6. **Deploy**
   - Click "Deploy"
   - Wait 3-5 minutes for models to download
   - Copy the endpoint URL (looks like: `https://api.runpod.ai/v2/xxxxx/run`)

### Testing Your Endpoint

```bash
# Health check
curl https://your-endpoint-url/health

# Generate song with vocals
curl -X POST https://your-endpoint-url/generate \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Song",
    "lyrics": "Walking on sunshine, feeling so fine",
    "style": "Upbeat pop with electronic beats",
    "duration": 15
  }'
```

### Expected Response

```json
{
  "success": true,
  "audio": "base64_encoded_mp3_data...",
  "duration": 15,
  "has_vocals": true,
  "title": "Test Song"
}
```

## Local Testing (Optional)

If you want to test locally before deploying:

```bash
# Install dependencies
pip install -r requirements.txt

# Run server
python app.py

# Test
curl http://localhost:8000/health
```

## Model Details

- **MusicGen Small**: 300M params, ~4GB VRAM, 32kHz output
- **Bark**: 4 sub-models, ~8GB VRAM, 24kHz output
- **Mixed Output**: 44.1kHz MP3 @ 192kbps

## Costs

RunPod Serverless (24GB tier):
- ~$0.00019 per second
- ~$0.006 per 30-second song
- Auto-scales to zero when idle
- No idle charges!

## Troubleshooting

**First generation is slow (~2-3 minutes)**
- Models are downloading on first request
- Subsequent requests are much faster (~30 seconds)

**Out of memory errors**
- Reduce duration to 15-20 seconds
- Enable model CPU offload in generate.py

**Connection timeout**
- Models are still loading, wait 5 minutes after deploy
- Check RunPod logs for download progress

## Next Steps

Once deployed:
1. Copy your endpoint URL
2. Add it to Replit as `GPU_API_ENDPOINT` secret
3. Replit will automatically start using it for generation
