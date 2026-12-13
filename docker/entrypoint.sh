#!/bin/bash
set -e

mkdir -p /var/run/sshd /root/.ssh
chmod 700 /root/.ssh

if [ "$(hostname)" = "node0" ]; then
    if [ ! -f /root/.ssh/id_ed25519 ]; then
        ssh-keygen -q -t ed25519 -N "" -f /root/.ssh/id_ed25519
    fi

    cp /root/.ssh/id_ed25519.pub /root/.ssh/authorized_keys
    chmod 600 /root/.ssh/id_ed25519
    chmod 600 /root/.ssh/authorized_keys
else
    i=0
    while [ ! -f /root/.ssh/authorized_keys ] || [ ! -f /root/.ssh/id_ed25519 ]; do
        i=$((i + 1))
        if [ "$i" -ge 60 ]; then
            echo "SSH key initialization timed out."
            exit 1
        fi
        sleep 1
    done
fi

cat > /root/.ssh/config <<'EOF'
Host node0 node1 node2
    User root
    IdentityFile /root/.ssh/id_ed25519
    IdentitiesOnly yes
    StrictHostKeyChecking no
    UserKnownHostsFile /dev/null
    LogLevel ERROR
    BatchMode yes
EOF

chmod 600 /root/.ssh/config
ssh-keygen -A

exec /usr/sbin/sshd -D -e
