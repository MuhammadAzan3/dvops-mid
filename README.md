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
5. **Deploy**: `docker compose up -d` on the same `portal-data` volume
6. **Health Check**: waits until the portal is healthy and answers HTTP

A failing test fails the build and skips every later stage, so the running portal and its
data are not touched. JUnit results are published and test containers are always removed.

### Jenkins setup (Windows, Docker Desktop)

- Global environment variable `DOCKER_BIN`: the folder that contains `docker.exe`
- Pipeline job: *Pipeline script from SCM*, Git, this repository, branch `*/main`, script path `Jenkinsfile`.
  After changing the branch, press *Build Now* once: push checks compare against the last
  build's branch
- Trigger: *GitHub hook trigger for GITScm polling*
- GitHub webhook: `https://<tunnel-host>/github-webhook/`, JSON, push events. The tunnel
  must be running: `ngrok http 8080`

## Evidence

Build #1 was a manual trial run that stopped at a Docker Hub stage, since removed. Builds
#2 to #5 were started by the webhook. Build #6 was manual, after switching the job to `main`.

| What it shows | Screenshot |
|---|---|
| Tests pass; settings come from the environment | [01-tests-and-settings](screenshots/01-tests-and-settings.png) |
| Task 2: submission saved with `docker run` | [02a-docker-run-and-submit](screenshots/02a-docker-run-and-submit.png) |
| Task 2: new container, same volume, submission still listed | [02b-docker-new-container-same-data](screenshots/02b-docker-new-container-same-data.png) |
| Task 3: `docker compose up` | [03a-compose-up](screenshots/03a-compose-up.png) |
| Task 3: Compose test service | [03b-compose-tests](screenshots/03b-compose-tests.png) |
| Task 3: data survives `down` and `up -d` | [03c-compose-down-up-persistence](screenshots/03c-compose-down-up-persistence.png) |
| Task 4: Pipeline script from SCM | [04a-job-from-scm](screenshots/04a-job-from-scm.png) |
| Task 4: webhook trigger | [04b-webhook-trigger](screenshots/04b-webhook-trigger.png) |
| Task 4: webhook deliveries | [04c-webhook-deliveries](screenshots/04c-webhook-deliveries.png) |
| Task 4: `docker version` in Jenkins | [04d-docker-version](screenshots/04d-docker-version.png) |
| Task 4: `docker compose version` in Jenkins | [04e-compose-version](screenshots/04e-compose-version.png) |
| Task 5: JUnit report | [05-junit-report](screenshots/05-junit-report.png) |
| Task 6: passing build #2, started by a push | [06a-build2-passing](screenshots/06a-build2-passing.png) |
| Task 6: submission saved | [06b-submission-saved](screenshots/06b-submission-saved.png) |
| Task 6: failing build #3 | [07a-build3-failed](screenshots/07a-build3-failed.png) |
| Task 6: Deploy skipped | [07b-build3-deploy-skipped](screenshots/07b-build3-deploy-skipped.png) |
| Task 6: portal unchanged after the failure | [07c-portal-after-failed-build](screenshots/07c-portal-after-failed-build.png) |
| Task 6: corrected build #4 | [08a-build4-fixed](screenshots/08a-build4-fixed.png) |
| Task 6: all stages pass | [08b-build4-stages](screenshots/08b-build4-stages.png) |
| Task 6: submission still there after redeploy | [08c-portal-after-fix](screenshots/08c-portal-after-fix.png) |
| Bonus: health-checked deployment | [08d-health-check](screenshots/08d-health-check.png) |
| Task 6: named volume | [09-volume-ls-inspect](screenshots/09-volume-ls-inspect.png) |
| Build history | [10-build-history](screenshots/10-build-history.png) |
