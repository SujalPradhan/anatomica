# Deploy to Cloud Run

Region `us-central1`, public, scale to zero, max 2 instances, 8 vCPU and 4Gi. The CPUs are for the Kokoro voice: it runs at about 0.7x realtime on 8 vCPU with the fp32 model (q8 and smaller sizes were slower than realtime). Billing is per request time, so idle costs nothing; the first voice clip after scale-to-zero takes about 10 s while the model loads. The repo-root `Dockerfile` builds the app and runs `server/index.mjs` on `$PORT` (8080).

## One-off setup

```sh
gcloud config set project YOUR_PROJECT_ID

gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com secretmanager.googleapis.com

printf '%s' 'YOUR_LLMFOUNDRY_TOKEN' | gcloud secrets create LLMFOUNDRY_TOKEN \
  --replication-policy=automatic --data-file=-

PROJECT_NUMBER=$(gcloud projects describe YOUR_PROJECT_ID --format='value(projectNumber)')
gcloud secrets add-iam-policy-binding LLMFOUNDRY_TOKEN \
  --member="serviceAccount:${PROJECT_NUMBER}-compute@developer.gserviceaccount.com" \
  --role=roles/secretmanager.secretAccessor
```

To rotate the token later:

```sh
printf '%s' 'NEW_TOKEN' | gcloud secrets versions add LLMFOUNDRY_TOKEN --data-file=-
```

## Deploy from source

Run from the repo root.

```sh
gcloud run deploy anatomica \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --min-instances 0 \
  --max-instances 2 \
  --cpu 8 \
  --memory 4Gi \
  --set-secrets LLMFOUNDRY_TOKEN=LLMFOUNDRY_TOKEN:latest \
  --set-env-vars GUIDE_MODEL=gemini-3-flash-preview,GUIDE_DAILY_CAP=500
```

## Verify

```sh
URL=$(gcloud run services describe anatomica --region us-central1 --format='value(status.url)')

curl -s "$URL/api/health"
# {"ok":true,"model":"gemini-3-flash-preview","hasKey":true,"voice":true}

curl -s -X POST "$URL/api/guide" -H 'Content-Type: application/json' \
  -d '{"subject":"plane","mode":"tour","messages":[],"state":{"selectedId":null,"explode":0,"peel":0,"hiddenGroups":[]}}'
```

`hasKey` must be `true`. If it is `false`, the secret is not mounted: check the `--set-secrets` flag and the accessor binding above.

Open `$URL` in a browser and run the guide from the UI.

## Notes

- The per-IP limit (20 requests / 10 min) and the daily cap (`GUIDE_DAILY_CAP`) are held in memory, so each instance counts separately.
- Logs: `gcloud run services logs read anatomica --region us-central1`. The token is never logged.
