#!/usr/bin/env bash
# Runs the shipped scripts' self-tests on one Linux distribution, inside a container of it, with the distribution's own
# git, bash and Python. .github/workflows/linux.yml calls it for each system the plugins support; by hand, with docker:
#
#   docker run --rm -v "$PWD:/src:ro" opensuse/tumbleweed bash /src/scripts/selftests/in-distro.sh
#
# It installs what the self-tests need, and runs them as a user of its own on a copy: root may write everywhere, so the
# tests on folders nobody can write would not run. Knows apt-get and zypper. Any argument goes to run-shipped.py.
set -euo pipefail

if command -v apt-get > /dev/null; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y -qq git python3 python3-yaml jq zsh curl locales poppler-utils > /dev/null
elif command -v zypper > /dev/null; then
  zypper -nq install git python3 python3-PyYAML jq zsh curl gawk findutils diffutils util-linux which glibc-locale poppler-tools > /dev/null
else
  echo "in-distro: neither apt-get nor zypper is here" >&2
  exit 2
fi

useradd -m tester
cp -R /src /home/tester/src
chown -R tester /home/tester/src
. /etc/os-release
echo "== $PRETTY_NAME: $(git --version), bash ${BASH_VERSION%%(*}, $(python3 --version)"
cd /home/tester/src
as_tester() { runuser -u tester -- env HOME=/home/tester "$@"; }
as_tester python3 scripts/selftests/hook_isolation_selftest.py
as_tester python3 scripts/selftests/run-shipped.py "$@"
