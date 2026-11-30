
# Apart-Hotel SaaS

A multi-tenant SaaS application for managing room cleaning schedules in apart-hotels, developed with FastAPI, SQLAlchemy, SQLite, and Docker. The application supports multiple tenants with isolated data. Each tenant can only access its own rooms and users.
> **_NOTE:_**  _Created as a task for the Cloud Computing subjet at ITMO University._
## 1. Requirements

The following instructions assume an Ubuntu Linux environment.

### Install Git and required packages

```bash
sudo apt update
sudo apt install git curl ca-certificates -y
```

### Install Docker Engine

```bash
sudo apt install docker.io -y
sudo apt update
```

Start Docker:

```bash
sudo systemctl enable --now docker
```

### Install uv

The `uv` package manager is required to run the Python client outside Docker.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Restart the terminal or reload the shell configuration to make `uv` available.

Verify the installations:

```bash
git --version
docker --version
uv --version
```

## 2. Clone the Repository

Clone the project repository:

```bash
git clone https://github.com/luizapauli/Cloud-Computing.git
```

Navigate to the project directory:

```bash
cd Cloud-Computing/Practical\ Work\ 6/
```

## 3. Build the Docker Image

Build the application image from the project source:

```bash
sudo docker build -t apart-hotel-saas .
```

## 4. Run the Application

Start the container:

```bash
sudo docker run -d \
  --name apart-hotel-saas \
  -p 8000:8000 \
  -v apart-hotel-data:/data \
  apart-hotel-saas
```

The API will be available at:

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

The SQLite database is stored in the persistent Docker volume `apart-hotel-data`. This ensures that database records are preserved when the container is stopped or removed.

To check the container:

```bash
sudo docker ps
```

To view application logs:

```bash
sudo docker logs apart-hotel-saas
```

## 5. Test Data and Credentials

Test data is initialized automatically when the application starts for the first time.

Two tenants and their receptionist accounts are created:

| Tenant ID | Hotel | Username | Password |
|---|---|---|---|
| `tenant_A` | Hotel A | `reception_A` | `12345` |
| `tenant_B` | Hotel B | `reception_B` | `12345` |

Sample room data:

- **Hotel A:** 2 registered rooms.
- **Hotel B:** 50 registered rooms, reaching the Standard plan limit.

The Standard plan allows up to 50 registered rooms.

The initialization process does not recreate existing records when the application restarts.

These credentials are intended for testing purposes only.

## 6. Run the Client

The `client.py` script runs directly on the Linux VM, outside the Docker container.

From the project root directory, install the Python dependencies:

```bash
uv sync
```

Start the interactive client:

```bash
uv run python -m src.client
```

The client will request login credentials.

Use one of the test accounts from Section 5.

After successful authentication, the following commands are available:

| Command | Description |
|---|---|
| `check_in` | Register a new guest stay. |
| `check_out` | Register a room checkout. |
| `room_cleaned` | Mark a room as cleaned. |
| `get_users` | Retrieve users belonging to the authenticated tenant. |
| `get_rooms` | Retrieve rooms belonging to the authenticated tenant. |
| `get_cleaning_schedule` | Retrieve the room cleaning schedule. |
| `help` | Display available commands. |
| `exit` | Exit the client. |

The client communicates with the API at `http://127.0.0.1:8000` and automatically uses the JWT token obtained during login.

Each tenant can only access its own data.

## 7. Stop and Restart the Application

Stop the container:

```bash
sudo docker stop apart-hotel-saas
```

Start it again:

```bash
sudo docker start apart-hotel-saas
```

To remove the container:

```bash
sudo docker rm -f apart-hotel-saas
```

The database volume remains intact even after the container is removed. Starting a new container with the same volume preserves the existing data.

## 8. Not included in the application

- Multiple access permissions per user role;
- Complete input validation;
- Interface.
> **_NOTE:_** _Features not included due to the focus of the practical work and lack of sufficient time for implementation_
