# Lab 0: Set up your laptop

[Labs](README.md) · next: [Lab 1 Run the platform locally](lab-1-run-the-platform.md)

**Goal:** the tools for labs 1 to 7 on your laptop. **Time:** 30 to 60 minutes. **Cost:** free.

## What you need

| Tool | For | Check with |
|---|---|---|
| Docker Desktop (Windows, Mac) or Docker Engine (Linux), with Compose v2.24 or newer | Labs 1 to 7 | `docker compose version` |
| Git | Getting the repo | `git --version` |
| Python 3.10 or newer | Unit tests, tools (labs 2, 7, 9) | `python --version` (Windows) or `python3 --version` |
| Ollama (optional) | A real local model in lab 5, part B | `ollama --version` |
| kind and kubectl (optional) | Lab 7 | `kind version`, `kubectl version --client` |
| Terraform 1.11 or newer (optional) | Lab 8 | `terraform version` |

Give Docker at least **4 GB of memory**, or **8 GB** if you will run Ollama in Docker
(Docker Desktop: Settings > Resources).

## Steps

**1. Get the repo.**

```bash
git clone https://github.com/umahanish/Airline-usecases.git
cd Airline-usecases/infrastructure/app
```

**2. Make a Python virtual environment** for the unit tests and tools.

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --require-hashes --no-deps -r requirements.lock
pip install pyyaml==6.0.3
```

Mac/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --require-hashes --no-deps -r requirements.lock
pip install pyyaml==6.0.3
```

`requirements.lock` pins every package with a hash, so pip installs exactly what the course was tested with.

**3. Run the unit tests.** They need no Docker and no model.

```bash
python -m unittest discover -s tests
```

Expected, after about 10 seconds: `Ran 29 tests ... OK`.

## Check it worked

- [ ] `docker compose version` prints v2.24 or newer.
- [ ] The unit tests end with `OK`.

## If it fails

| What you see | What to do |
|---|---|
| `Activate.ps1 cannot be loaded because running scripts is disabled` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate again |
| `No matching distribution found for scikit-learn==1.8.0` | Your Python is older than 3.10: install a newer one |
| `docker: command not found` or `Cannot connect to the Docker daemon` | Start Docker Desktop, or `sudo systemctl start docker` on Linux |
