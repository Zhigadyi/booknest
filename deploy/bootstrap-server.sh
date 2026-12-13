#!/usr/bin/env bash
# Первичная подготовка VPS (Ubuntu 22.04/24.04), запуск от root ОДИН раз:  sudo bash deploy/bootstrap-server.sh
# ВАЖНО: перед запуском убедитесь, что вход по SSH-ключу работает (в соседнем терминале) — скрипт отключает вход по паролю.
set -euo pipefail

[ "$(id -u)" -eq 0 ] || { echo "Запустите от root (sudo)"; exit 1; }
[ -s /root/.ssh/authorized_keys ] || [ -n "$(find /home -maxdepth 3 -name authorized_keys -size +0 2>/dev/null)" ] || {
  echo "Не найден ни один authorized_keys — вы потеряете доступ после отключения пароля. Добавьте SSH-ключ и повторите."; exit 1; }

echo "== 1. Обновление системы"
export DEBIAN_FRONTEND=noninteractive
apt-get update -y && apt-get upgrade -y
apt-get install -y ca-certificates curl gnupg ufw fail2ban unattended-upgrades git

echo "== 2. Docker и Compose (официальный репозиторий Docker)"
if ! command -v docker >/dev/null; then
  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
  chmod a+r /etc/apt/keyrings/docker.asc
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
    > /etc/apt/sources.list.d/docker.list
  apt-get update -y
  apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
fi
systemctl enable --now docker

echo "== 3. SSH: только ключи, root без пароля"
cat > /etc/ssh/sshd_config.d/99-hardening.conf <<'CONF'
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin prohibit-password
CONF
sshd -t && systemctl reload ssh

echo "== 4. Firewall: только 22, 80, 443"
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

echo "== 5. fail2ban и автоматические обновления безопасности"
systemctl enable --now fail2ban
dpkg-reconfigure -f noninteractive unattended-upgrades

echo "Готово. Проверка: ufw status verbose; sshd -T | grep -E 'passwordauthentication|permitrootlogin'"
