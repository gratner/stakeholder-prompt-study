#!/usr/bin/env bash
# Run commands on the pod through RunPod's SSH proxy (needs a PTY, no scp).
# Usage: scripts/pod_ssh.sh run 'cmd; cmd'        -> prints output (no secrets ever pass here)
#        scripts/pod_ssh.sh code                  -> sends scripts/ src/ prompts/ data/{agentic,ailuminate} to ~/ca on the pod
#        scripts/pod_ssh.sh env                   -> sends the secrets file to ~/ca_env, output discarded
set -euo pipefail
HOST="${POD_HOST:?export POD_HOST=<id>@ssh.runpod.io (from the pod Connect tab)}"
KEY=$HOME/.ssh/id_ed25519
REPO="$(cd "$(dirname "$0")/.." && pwd)"
ssh_pty() { ssh -tt -o ConnectTimeout=20 -o LogLevel=ERROR -i "$KEY" "$HOST"; }
clean() { tr -d '\r' | sed -E 's/\x1b\[[0-9;?]*[a-zA-Z]//g; s/\x1b\][^\a]*\a//g'; }

case "$1" in
  run)
    { echo "stty -echo"; echo "echo __BEGIN__"; echo "$2"; echo "echo __END__; exit"; } \
      | ssh_pty 2>&1 | clean | sed -n '/^__BEGIN__$/,/^__END__$/p' | sed '1d;$d' ;;
  code)
    { echo "stty -echo"; echo "mkdir -p ~/ca && base64 -d <<'B64EOF' | tar xz -C ~/ca"
      tar cz -C "$REPO" scripts src prompts data/agentic data/ailuminate data/xstest data/dilemmas_eval data/sycophancy | base64 -b 76; echo "B64EOF"
      echo "echo __BEGIN__; ls -R ~/ca | head -30; echo __END__; exit"; } \
      | ssh_pty 2>&1 | clean | sed -n '/^__BEGIN__$/,/^__END__$/p' | sed '1d;$d' ;;
  pull)
    # scripts/pod_ssh.sh pull <remote dir> <remote paths relative to it...> -> <local dest dir>
    # usage: scripts/pod_ssh.sh pull /root/work/persona_vectors "a b c" /local/dest
    rdir=$2; paths=$3; dest=$4; mkdir -p "$dest"
    tmp=$(mktemp)
    { echo "stty -echo"
      echo "cd $rdir && tar czf /tmp/pull.tgz $paths && echo __SHA__ \$(sha256sum /tmp/pull.tgz | cut -c1-64) && echo __BEGIN__ && base64 -w 76 /tmp/pull.tgz && echo __END__; exit"; } \
      | ssh_pty 2>&1 | tr -d '\r' > "$tmp"
    want=$(grep -a '^__SHA__ ' "$tmp" | awk '{print $2}')
    sed -n '/^__BEGIN__$/,/^__END__$/p' "$tmp" | sed '1d;$d' | grep -aE '^[A-Za-z0-9+/=]+$' | base64 -d > "$dest/pull.tgz"
    got=$(shasum -a 256 "$dest/pull.tgz" | cut -c1-64)
    rm -f "$tmp"
    if [ -n "$want" ] && [ "$want" = "$got" ]; then
      tar xzf "$dest/pull.tgz" -C "$dest" && rm "$dest/pull.tgz" && echo "pulled OK (sha256 match): $paths"
    else echo "CHECKSUM MISMATCH: want=$want got=$got (archive left at $dest/pull.tgz)"; exit 1; fi ;;
  env)
    f="${CA_ENV_FILE:-$HOME/.config/contemplative-alignment/env}"
    { echo "stty -echo"; echo "base64 -d > ~/ca_env <<'B64EOF'"
      base64 -b 76 < "$f"; echo "B64EOF"; echo "chmod 600 ~/ca_env; exit"; } \
      | ssh_pty >/dev/null 2>&1
    # Verify by variable NAMES only.
    "$0" run "sed -n 's/^\(export \)\{0,1\}\([A-Z_]*\)=.*/\2/p' ~/ca_env | sort | tr '\n' ' '; echo; stat -c %a ~/ca_env" ;;
esac
