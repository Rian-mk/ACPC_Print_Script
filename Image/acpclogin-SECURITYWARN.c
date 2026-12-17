#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#define REMOTE_HOST "172.23.134.40"
#define REMOTE_USER "backupuser"
#define SSHFS_FIXED_PASSWORD "kavarv"
#define MOUNT_POINT "/home/acpc/Desktop/repository"
#define CREDS_FILE "/home/acpc/.credentials"

int main() {
    char username[128], password[128];
    char path[256];
    char mount_cmd[1024];
    FILE *f;
    struct stat st;

    const char *home = getenv("HOME");
    if (!home) {
        fprintf(stderr, "Error: cannot determine HOME directory.\n");
        return 1;
    }

    char creds_path[512];
    snprintf(creds_path, sizeof(creds_path), "%s/.credentials", home);

    // --- Check if credentials file exists
    if (stat(creds_path, &st) == 0) {
        printf("Using saved credentials from %s\n", creds_path);
        f = fopen(creds_path, "r");
        if (!f) {
            perror("fopen");
            return 1;
        }

        if (fscanf(f, "username=%127s\npassword=%127s", username, password) != 2) {
            fprintf(stderr, "Invalid credentials file format.\n");
            fclose(f);
            return 1;
        }
        fclose(f);
    } else {
        // Prompt user for username
        printf("Enter acpc username: ");
        fflush(stdout);
        if (!fgets(username, sizeof(username), stdin)) {
            fprintf(stderr, "Error reading username.\n");
            return 1;
        }
        username[strcspn(username, "\n")] = 0; // remove newline

        while (strlen(username) == 0) {
            printf("username cannot be empty\nEnter acpc username: ");
            fflush(stdout);
            if (!fgets(username, sizeof(username), stdin)) return 1;
            username[strcspn(username, "\n")] = 0;
        }

        // Prompt user for password (hidden)
        char *p = getpass("Enter sftp password: ");
        strncpy(password, p, sizeof(password) - 1);
        password[sizeof(password) - 1] = '\0';

        while (strlen(password) == 0) {
            p = getpass("password cannot be empty, re-enter: ");
            strncpy(password, p, sizeof(password) - 1);
            password[sizeof(password) - 1] = '\0';
        }

        // Save credentials
        f = fopen(creds_path, "w");
        if (!f) {
            perror("fopen");
            return 1;
        }
        fprintf(f, "username=%s\npassword=%s\n", username, password);
        fclose(f);
        chmod(creds_path, 0600);
    }

    // --- Prepare remote dir
    snprintf(path, sizeof(path), "%s_%s", username, password);

    // --- Ensure mount point exists
    struct stat mp;
    if (stat(MOUNT_POINT, &mp) != 0) {
        char mkdir_cmd[256];
        snprintf(mkdir_cmd, sizeof(mkdir_cmd), "mkdir -p %s", MOUNT_POINT);
        system(mkdir_cmd);
    }

    // --- Build sshfs command
    snprintf(
        mount_cmd, sizeof(mount_cmd),
        "bash -c \"sshfs %s@%s:/%s %s "
        "-o password_stdin,reconnect,ServerAliveInterval=15,ServerAliveCountMax=3,cache=yes,"
        "StrictHostKeyChecking=no,UserKnownHostsFile=/dev/null,"
        "uid=%d,gid=%d,umask=022 <<< '%s'\"",
        REMOTE_USER, REMOTE_HOST, path, MOUNT_POINT,
        getuid(), getgid(), SSHFS_FIXED_PASSWORD
    );


    int ret = system(mount_cmd);
    if (ret != 0) {
        fprintf(stderr, "sshfs mount failed with code %d\n", ret);
        return 1;
    }

    printf("Logged in!\n");
    return 0;
}
