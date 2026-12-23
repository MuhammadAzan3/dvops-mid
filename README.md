# Assignment Submission Portal

A Flask portal that stores submissions in SQLite inside one data directory. It runs in
Docker and is tested and deployed by Jenkins on every push.

| Variable | Default in the image | Meaning |
|---|---|---|
| `DATA_DIR` | `/data` | Directory that holds `submissions.db` |
| `PORT` | `5000` | Port the portal listens on (`0.0.0.0`) |

## Method 1: Dockerfile

```powershell
docker build -t assignment-portal:latest .
docker run --rm assignment-portal:latest pytest -v -p no:cacheprovider tests
docker run -d --name portal-docker -p 5050:5000 -v portal-docker-data:/data assignment-portal:latest
```

Open http://localhost:5050. To check persistence, save a submission, then remove the
container and start a new one on the same volume:

```powershell
docker rm -f portal-docker
docker run -d --name portal-docker -p 5050:5000 -v portal-docker-data:/data assignment-portal:latest
```

## Method 2: Docker Compose

```powershell
docker compose up -d --build
docker compose run --rm tests
docker compose down
docker compose up -d
```

Open http://localhost:5000. Submissions are in the named volume `portal-data`.

- `docker compose down` removes the containers and network. The volume stays, so submissions survive.
- `docker compose down -v` also deletes `portal-data`, so **all saved submissions are lost**.

```powershell
docker volume ls
docker volume inspect portal-data
```

## Tests

The three midterm tests each use their own temporary directory. The Compose `tests`
service also has no volume and no network, so tests cannot reach the portal's real data.

## Jenkins pipeline

`Jenkinsfile` stages, in order:

1. **Docker Info**: prints `docker version` and `docker compose version`
2. **Build**: builds the image, tagged with the commit SHA
3. **Test with Docker**: runs the tests with `docker run`
4. **Test with Compose**: runs the same tests through the `tests` service
5. **Push to Docker Hub**: pushes the tested image, tagged with the commit SHA
6. **Deploy**: `docker compose up -d` on the same `portal-data` volume
7. **Health Check**: waits until the portal is healthy and answers HTTP

A failing test fails the build and skips every later stage, so the running portal and its
data are not touched. JUnit results are published and test containers are always removed.

### Jenkins setup (Windows, Docker Desktop)

- Global environment variable `DOCKER_BIN`: the folder that contains `docker.exe`
- Credential `dockerhub` (username with password): Docker Hub username and access token
- Pipeline job: *Pipeline script from SCM*, Git, this repository, script path `Jenkinsfile`
- Trigger: *GitHub hook trigger for GITScm polling*
- GitHub webhook: `https://<tunnel-host>/github-webhook/`, JSON, push events. The tunnel
  must be running: `ngrok http 8080`

## Evidence

Screenshots are in [`screenshots/`](screenshots).
