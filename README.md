# Two-Tier Flask & MySQL CI/CD Pipeline on AWS EC2

A containerized two-tier web application (**Flask** + **MySQL**) automated with **Jenkins**, **Docker**, and **Docker Compose** on an **AWS EC2** Linux instance. Pushing commits to `main` on `https://github.com/harikiranreddy11-cmd/Two-tire_project.git` triggers a Jenkins pipeline that builds the Flask Docker image and deploys the two-container stack with persistent MySQL storage.

<img width="1716" height="917" alt="Screenshot 2026-12-15 041451" src="https://github.com/user-attachments/assets/a5215dde-078c-450a-a501-1a94deafd884" />

---

## Architecture Overview

```text
+--------------------------------------------------------+
| Developer (Git Bash / EC2)                             |
|   └─► git push origin main ──► GitHub (Two-tire_project)
+--------------------------------------------------------+
                            |
                            ▼ (Webhook :8080/github-webhook/)
+--------------------------------------------------------+
| AWS EC2 Server (two-tire)                              |
|                                                        |
|   +------------------------------------------------+   |
|   | Jenkins (:8080)                                |   |
|   |   1. Checkout code                             |   |
|   |   2. docker build -t flask-app:latest ./app    |   |
|   |   3. docker compose down || true               |   |
|   |      && docker compose up -d                   |   |
|   +------------------------------------------------+   |
|                           |                            |
|                           ▼                            |
|   +------------------------------------------------+   |
|   | Docker Bridge Network (app_network)            |   |
|   |                                                |   |
|   |   +----------------------+  +--------------+   |   |
|   |   | flask_web_app (:5000)|─►| flask_mysql  |   |   |
|   |   | Flask + Python 3.9   |  | MySQL 8.0    |   |   |
|   |   +----------------------+  | (:3306)      |   |   |
|   |             ▲               +-------+------+   |   |
|   +-------------|-----------------------|----------+   |
|                 |                       ▼              |
|         Browser (:5000)         Volume: mysql_data     |
+--------------------------------------------------------+ 
```
### How the Two Tiers Work Together
1. **Application Tier (`flask_web_app`):** Runs a Flask server (`app/app.py`) on port `5000` (`0.0.0.0:5000`), renders `app/templates/index.html` with `"Welcome to DevOps Cloud"` and the current `socket.gethostname()`, initializes the `messages` table with startup retry logic, and handles `GET /` and `POST /submit`.
2. **Database Tier (`flask_mysql_container`):** Runs `mysql:8.0` on a private Docker bridge network (`app_network`) with data persisted in the named `mysql_data` volume (`/var/lib/mysql`) and a `mysqladmin ping` healthcheck so `web` waits until the database is healthy before starting.  
---

## Repository Structure

```text
Two-tire_project/
├── app/
│   ├── app.py
│   ├── Dockerfile
│   ├── requirments.txt
│   └── templates/
│       └── index.html
├── docker-compose.yml
├── Jenkinsfile
├── .env.example
├── .gitignore
└── README.md
```
---

## Environment Variables

`app/app.py` and `docker-compose.yml` read database configuration from environment variables (falling back to defaults when unset):

| Variable | Purpose | Example / Default |
| :--- | :--- | :--- |
| `MYSQL_HOST` | Hostname of MySQL service on Docker network | `MySQL` (or `db`) |
| `MYSQL_USER` | Application database username | `appuser` |
| `MYSQL_PASSWORD` | Application database password | `password` |
| `MYSQL_DB` | Target database name | `devops_db` |
| `MYSQL_ROOT_PASSWORD` | MySQL root password for initialization/healthcheck | `root-password` |

> **Security Note:** Never commit a real `.env` file containing production credentials to Git. Keep `.env` listed in `.gitignore` and use `.env.example` as a reference template.

---
## Step-by-Step Setup on EC2 (`two-tire`)

### 1. Configure EC2 Security Group
Allow inbound traffic on the required ports:
* **Port `22` (TCP):** SSH access (restrict to your IP where possible)
* **Port `8080` (TCP):** Jenkins web dashboard
* **Port `5000` (TCP):** Flask web application
  
  <img width="1576" height="696" alt="Screenshot 2026-12-15 211827" src="https://github.com/user-attachments/assets/dfa8f5be-330f-441b-90d6-d43edb2c48f8" />


*(Keep database port `3306` closed to public internet traffic; containers communicate over the internal Docker network.)*

### 2. Install Docker, Compose v2 Plugin, Buildx (>= 0.17.0), and Jenkins
On your EC2 host, ensure Docker is running, Docker Compose v2 (`docker compose`) and `docker buildx` (`0.17.0` or newer) are installed, and `jenkins` is in the `docker` group:

```bash
sudo systemctl enable --now docker
docker --version
docker compose version
docker buildx version

sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
sudo systemctl is-active jenkins
```

### 3. Clone / Prepare the Project and Push to GitHub
```bash
cd /root/Two-tire_project
git status
git add .
git commit -m "Update project files and README"
git push -u origin main
```

### 4. Create the Jenkins Pipeline Job
1. Open `http://<EC2-PUBLIC-IP>:8080` and sign in to Jenkins.
2. Click **New Item**, enter a job name (for example `job` or `two-tire-flask-pipeline`), select **Pipeline**, and click **OK**.
3. Under **Build Triggers**, check **GitHub hook trigger for GITScm polling** (optional if triggering manually or via webhook).
4. Under **Pipeline**:
   * **Definition:** `Pipeline script from SCM`
   * **SCM:** `Git`
   * **Repository URL:** `https://github.com/harikiranreddy11-cmd/Two-tire_project.git`
   * **Branch Specifier:** `*/main`
   * **Script Path:** `Jenkinsfile`
5. Click **Save** and click **Build Now**.

 
### 5. Optional: Add a GitHub Webhook
In your GitHub repository (`Settings -> Webhooks -> Add webhook`):
* **Payload URL:** `http://<EC2-PUBLIC-IP>:8080/github-webhook/`
* **Content type:** `application/json`
* **Events:** **Just the push event**

---

## Verification & Local Testing
After a successful Jenkins run (or when testing manually inside `/root/Two-tire_project`):

```bash
# Check running containers and health status
docker ps -a
docker compose ps


# Verify HTTP response on port 5000
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:5000
```
<img width="1636" height="80" alt="Screenshot 2026-12-15 035905" src="https://github.com/user-attachments/assets/3fd566e1-7d7a-4ddd-99bc-3c29d6c8eed2" />

Open `http://<EC2-PUBLIC-IP>:5000` in a browser, confirm **"Welcome to DevOps Cloud"** and the host badge appear, submit a test message, and restart the `web` container (`docker compose restart web`) to verify the message persists from MySQL.

<img width="1327" height="961" alt="Screenshot 2026-12-15 041839" src="https://github.com/user-attachments/assets/7584239c-aede-4188-b5ad-a2c8ac73298a" />
<img width="1057" height="833" alt="Screenshot 2026-12-15 041900" src="https://github.com/user-attachments/assets/32b7a52e-8251-469a-b6cc-ca351830b659" />


---

## Common Issues & Fixes Encountered During Setup

* **`fatal: not a git repository` when running Git commands:** You ran `git` outside a Git working directory (such as `/root`). `cd` into `/root/Two-tire_project` and run `git init` before adding remotes or committing.
* **YAML indentation / env var errors in `docker-compose.yml`:** List items under `volumes`, `ports`, and `networks` must be indented under their keys, and `web` must pass `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`, and `MYSQL_DB` so `app.py` connects properly.
* **`ERROR: Cannot connect to the Docker daemon at unix:///var/run/docker.sock` in Jenkins:** Start Docker (`sudo systemctl enable --now docker`), add `jenkins` to the `docker` group (`sudo usermod -aG docker jenkins`), and restart Jenkins (`sudo systemctl restart jenkins`).
* **`docker: 'compose' is not a docker command`:** Install the Docker Compose v2 CLI plugin in `/usr/local/lib/docker/cli-plugins/docker-compose` (or via `docker-compose-plugin`) and restart Jenkins.
* **`compose build requires buildx 0.17.0 or later`:** Upgrade `docker buildx` to `v0.17.0+` in `/usr/local/lib/docker/cli-plugins/docker-buildx` and restart Jenkins.
* **Out-of-memory (OOM) kills on small EC2 instances:** If `docker compose build` or Jenkins runs out of memory on a low-RAM instance, add a swapfile (for example `2G`) and monitor `free -h` and system logs.
