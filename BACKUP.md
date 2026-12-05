# SaaS Backup and Recovery Experiment

## 1. Overview

This experiment simulates a backup, storage failure, and recovery process for the Apart-Hotel Management SaaS application.

The objective is to verify that the database can be restored after a failure and measure the Recovery Time Objective (RTO) and Recovery Point Objective (RPO).

The experiment uses `simulation.sh` to automate the backup, failure, and recovery operations.

## 2. Lab Environment

The experiment was performed using the following environment:

| Item | Configuration |
|---|---|
| Hypervisor | Oracle VirtualBox 7.2.22 |
| Guest OS | Debian 13.7.0 |
| Docker version | 26.1.5+dfsg1 |
| Virtual CPUs | 2 |
| Memory | 2000 MB |

The application runs inside a Docker container named `apart-hotel-saas`, using a Docker volume named `apart-hotel-data` to store the SQLite database.

The backup is stored separately from the Docker volume, inside the project's `backups` directory.

## 3. Prerequisites

Before running the experiment, make sure that:

- Docker is installed and running.
- The SaaS application has been built and initialized.
- The application container is running.
- The Docker volume `apart-hotel-data` exists.
- The project dependencies are installed.

The following commands assume that you are in the project root directory:

```bash
cd "Cloud-Computing/Practical Work 6"
```

## 4. Prepare the Experiment

First, initialize the application and check the existing room records:

```bash
uv run python -m src.client
```

Log in using the Tenant_A credentials:

| Field | Value |
|---|---|
| Username | `reception_A` |
| Password | `12345` |

Use the `get_rooms` command to verify that the initial rooms (101 to 105) are present. Then, `exit` the client.

Give execution permission to the simulation script:

```bash
chmod +x simulation.sh
```

## 5. Create and Verify the Backup

Run the backup operation:

```bash
./simulation.sh backup
```

The script creates the `backups` directory if it does not exist and stores the database backup in:

```text
./backups/backup.tar.gz
```

Verify that the backup exists:

```bash
ls -lh ./backups/
realpath ./backups/backup.tar.gz
```

Check the Docker volume location:

```bash
docker volume inspect apart-hotel-data --format '{{.Mountpoint}}'
```

> _The backup and the Docker volume should be stored in __different locations__. This is important because the backup must remain available if the original volume is removed._

### Add a Record After the Backup

Before simulating the failure, open the application again:

```bash
uv run python -m src.client
```

Log in with the Tenant_A credentials and use the `check_in` command to add another room.

For this experiment, room **106** was added.

Exit the client after confirming that the new record was created.

> _You can add as many records as you want, but have in mind that **they will all be lost**_

## 6. Simulate Storage Failure

Run the failure operation:

```bash
./simulation.sh failure
```

The script stops and removes the application container, then removes the Docker volume `apart-hotel-data`.

Verify that the volume no longer exists:

```bash
docker volume inspect apart-hotel-data
```

Docker should report that the volume cannot be found.

The backup should still be available in the `backups` directory because it was stored outside the removed volume. Check with:

```bash
ls -lh ./backups/
```

## 7. Recover the Application

Run the recovery operation:

```bash
./simulation.sh recovery
```

The script performs the following operations:

1. Creates a new Docker volume.
2. Restores the SQLite database from `backup.tar.gz`.
3. Recreates the application container using the existing image.
4. Starts the application.

Check that the container is running:

```bash
docker ps
```
Check that the volume exists:

```bash
docker volume inspect apart-hotel-data
```

## 8. Verify the Recovered Data

Open the application again:

```bash
uv run python -m src.client
```

Log in using the Tenant_A credentials and run:

```text
get_rooms
```

Verify that rooms 101 to 105 are present.

Room 106 should be missing because it was created after the backup and was therefore not included in the restored database.

After verification, exit the client and stop the application:

```bash
docker stop apart-hotel-saas
```

## 9. Calculate RTO and RPO

The experiment records three timestamps:

| Timestamp | Meaning |
|---|---|
| `t_backup` | Time when the backup was created |
| `t_failure` | Time immediately before the failure |
| `t_recovered` | Time after the recovery process finished |

The measurements are calculated as follows:

### Recovery Time Objective (RTO)

```text
RTO = t_recovered - t_failure
```

This measures how long the application takes to recover after a failure.

### Recovery Point Objective (RPO)

```text
RPO = t_failure - t_backup
```

This measures the potential data loss window between the latest backup and the failure.

### Proposed Targets

| Metric | Target |
|---|---|
| RTO | 5 minutes or less |
| RPO | 15 minutes or less |

### Results from the Experiment

| Metric | Measured result | Target | Target met? |
|---|---:|---:|---|
| RTO | 53 seconds | 5 minutes | Yes |
| RPO | 5 minutes and 25 seconds | 15 minutes | Yes |

Five initial room records were recovered (101–105), while room 106 was lost because it was created after the backup.

Both proposed recovery objectives were achieved during the experiment.

## 10. Important Notes

- The failure operation is destructive: it removes the application container and the Docker volume containing the database.
- Always create and verify the backup before running the failure operation.
- Keep the backup outside the Docker volume to ensure it survives the simulated storage loss.
- The recovery operation requires the Docker image to remain available.
- The measured RTO and RPO are specific to this experiment and may vary in other environments.